import CoreML
import Foundation
import Metal

enum WorkerError: Error { case invalidRequest, missingGPU, captureUnavailable }

/// Read exactly one frame even when a pipe splits a write.
func readBytes(_ count: Int, allowEOF: Bool = false) throws -> Data? {
    var bytes = Data()
    while bytes.count < count {
        let next = try FileHandle.standardInput.read(upToCount: count - bytes.count)
        guard let next, !next.isEmpty else {
            if allowEOF && bytes.isEmpty { return nil }
            throw WorkerError.invalidRequest
        }
        bytes.append(next)
    }
    return bytes
}

func floats(_ n: Int) throws -> [Float] {
    let bytes = try readBytes(n * 4)!
    return bytes.withUnsafeBytes { raw in
        (0..<n).map { raw.loadUnaligned(fromByteOffset: $0 * 4, as: Float.self) }
    }
}

func reply(_ tensor: MLTensor) async throws {
    let values = await tensor.shapedArray(of: Float.self).scalars
    guard values.allSatisfy({ $0.isFinite }) else { throw WorkerError.invalidRequest }
    try FileHandle.standardOutput.write(contentsOf: values.withUnsafeBytes { Data($0) })
}

// Bias-first row-major layout matches the Sol and Metal references.
func evaluate(_ n: Int, gradient: Bool) async throws {
    let w = try floats(545)
    let hidden = MLTensor(shape: [16,32], scalars: (0..<528).filter { $0 % 33 != 0 }.map { w[$0] })
    let bias = MLTensor(stride(from: 0, to: 528, by: 33).map { w[$0] })
    let output = MLTensor(shape: [16,1], scalars: w[529...])
    let x = MLTensor(shape: [n,32], scalars: try floats(n * 32))
    let h = (x.matmul(hidden.transposed()) + bias).clamped(to: 0...)
    let y = h.matmul(output) + MLTensor(w[528])
    if !gradient { try await reply(y); return }
    let target = MLTensor(shape: [n,1], scalars: try floats(n))
    let dy = (y - target) * MLTensor(2.0 / Float(n))
    let dh = dy.matmul(output.transposed()) * h.sign()
    let db = dh.sum(alongAxes: 0).reshaped(to: [16,1])
    let dw = dh.transposed().matmul(x)
    let first = MLTensor(concatenating: [db,dw], alongAxis: 1).reshaped(to: [528])
    let last = h.transposed().matmul(dy).reshaped(to: [16])
    try await reply(MLTensor(concatenating: [first,dy.sum().reshaped(to: [1]),last]))
}

@main struct Worker {
    static func main() async throws {
        guard CommandLine.arguments.count == 2,
              ["coreml", "coreml-cpu"].contains(CommandLine.arguments[1]) else {
            throw WorkerError.invalidRequest
        }
        let cpu = CommandLine.arguments[1] == "coreml-cpu"
        let device = cpu ? nil : MTLCreateSystemDefaultDevice()
        guard cpu || device != nil else { throw WorkerError.missingGPU }
        let policy: MLComputePolicy = cpu ? .cpuOnly : .cpuAndGPU
        fputs("Core ML \(policy), device \(device?.name ?? "CPU")\n", stderr)
        try FileHandle.standardOutput.write(contentsOf: Data([82]))
        var capture = ProcessInfo.processInfo.environment["TERRA_GPU_CAPTURE"]
        try await withMLTensorComputePolicy(policy) {
            while let header = try readBytes(8, allowEOF: true) {
                let (op,n) = header.withUnsafeBytes {
                    ($0.loadUnaligned(as: UInt32.self), Int($0.loadUnaligned(fromByteOffset: 4, as: UInt32.self)))
                }
                guard op <= 1, (1...65536).contains(n) else { throw WorkerError.invalidRequest }
                let record = !cpu && op == 1 && capture != nil
                if record {
                    let manager = MTLCaptureManager.shared()
                    guard manager.supportsDestination(.gpuTraceDocument) else { throw WorkerError.captureUnavailable }
                    let descriptor = MTLCaptureDescriptor()
                    descriptor.captureObject = device
                    descriptor.destination = .gpuTraceDocument
                    descriptor.outputURL = URL(fileURLWithPath: capture!)
                    try manager.startCapture(with: descriptor)
                }
                defer { if record { MTLCaptureManager.shared().stopCapture(); capture = nil } }
                try await evaluate(n, gradient: op == 1)
            }
        }
    }
}
