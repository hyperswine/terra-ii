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

// Each output neuron has one bias followed by its row of incoming weights.
struct Layer {
    let weights: MLTensor
    let bias: MLTensor
    let inputs: Int
    let outputs: Int
}

struct Network {
    let layers: [Layer]

    init(_ raw: [Float], sizes: [Int]) {
        var built: [Layer] = []
        var offset = 0
        for (inputs, outputs) in zip(sizes, sizes.dropFirst()) {
            var w: [Float] = [], b: [Float] = []
            w.reserveCapacity(inputs * outputs)
            for _ in 0..<outputs {
                b.append(raw[offset])
                w.append(contentsOf: raw[(offset+1)..<(offset+1+inputs)])
                offset += inputs + 1
            }
            built.append(Layer(weights: MLTensor(shape: [outputs, inputs], scalars: w),
                               bias: MLTensor(b), inputs: inputs, outputs: outputs))
        }
        layers = built
    }

    func evaluate(_ n: Int, gradient: Bool, policyDerivative: Bool = false) throws -> MLTensor {
        var activation = MLTensor(shape: [n,layers[0].inputs], scalars: try floats(n * layers[0].inputs))
        var inputs: [MLTensor] = []
        for (i, layer) in layers.enumerated() {
            inputs.append(activation)
            activation = activation.matmul(layer.weights.transposed()) + layer.bias
            if i + 1 < layers.count { activation = activation.clamped(to: 0...) }
        }
        guard gradient else { return activation }
        // RL supplies d(loss)/d(score) from each complete legal-action group.
        // Supervised training supplies a target and uses the mean squared error.
        let signal = MLTensor(shape: [n,1], scalars: try floats(n))
        var delta = policyDerivative ? signal : (activation - signal) * MLTensor(2.0 / Float(n))
        var gradients: [MLTensor] = []
        for i in layers.indices.reversed() {
            let layer = layers[i]
            let db = delta.sum(alongAxes: 0).reshaped(to: [layer.outputs,1])
            let dw = delta.transposed().matmul(inputs[i])
            gradients.append(MLTensor(concatenating: [db,dw], alongAxis: 1).reshaped(to: [-1]))
            if i > 0 { delta = delta.matmul(layer.weights) * inputs[i].sign() }
        }
        return MLTensor(concatenating: gradients.reversed())
    }
}

// For larger models keep parameters and optimizer state in this process.
struct Optimizer {
    var weights: [Float], first: [Float], second: [Float]
    var step = 0
    init(_ initial: [Float]) {
        weights = initial
        first = Array(repeating: 0, count: initial.count)
        second = first
    }
    mutating func update(_ gradient: [Float], learningRate: Double = 0.003) throws {
        step += 1
        let rate = Float(learningRate * sqrt(1 - pow(0.999, Double(step))) / (1 - pow(0.9, Double(step))))
        for k in weights.indices {
            let g = gradient[k]
            guard g.isFinite else { throw WorkerError.invalidRequest }
            first[k] = 0.9 * first[k] + 0.1 * g
            second[k] = 0.999 * second[k] + 0.001 * g * g
            weights[k] -= rate * first[k] / (sqrt(second[k]) + 1e-8)
        }
    }
}

@main struct Worker {
    static func main() async throws {
        guard (2...4).contains(CommandLine.arguments.count),
              ["coreml", "coreml-cpu"].contains(CommandLine.arguments[1]) else {
            throw WorkerError.invalidRequest
        }
        let shape = CommandLine.arguments.count >= 3 ? CommandLine.arguments[2] : "16"
        let parts = shape.split(separator: ",", omittingEmptySubsequences: false)
        let widths = parts.compactMap { Int($0) }
        guard (1...2).contains(widths.count), widths.count == parts.count,
              widths.allSatisfy({ (1...2048).contains($0) }) else { throw WorkerError.invalidRequest }
        guard let inputs = Int(CommandLine.arguments.count == 4 ? CommandLine.arguments[3] : "32"),
              (1...1024).contains(inputs) else { throw WorkerError.invalidRequest }
        let sizes = [inputs] + widths + [1]
        let count = zip(sizes,sizes.dropFirst()).reduce(0) { $0 + ($1.0 + 1) * $1.1 }
        var optimizer: Optimizer?
        var resident: Network?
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
                guard op <= 6, (1...65536).contains(n) else { throw WorkerError.invalidRequest }
                let record = !cpu && (op == 1 || op == 3 || op == 6) && capture != nil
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
                switch op {
                case 0,1:
                    let model = Network(try floats(count), sizes: sizes)
                    try await reply(model.evaluate(n, gradient: op == 1))
                case 2:
                    let initial = try floats(count)
                    optimizer = Optimizer(initial)
                    resident = Network(initial, sizes: sizes)
                    try FileHandle.standardOutput.write(contentsOf: Data([82]))
                case 3,6:
                    guard let model = resident, optimizer != nil else { throw WorkerError.invalidRequest }
                    let gradient = try model.evaluate(n, gradient: true, policyDerivative: op == 6)
                    try await optimizer!.update(gradient.shapedArray(of: Float.self).scalars, learningRate: op == 6 ? 0.0001 : 0.003)
                    resident = Network(optimizer!.weights, sizes: sizes)
                    try FileHandle.standardOutput.write(contentsOf: Data([82]))
                case 4:
                    guard let opt = optimizer else { throw WorkerError.invalidRequest }
                    try FileHandle.standardOutput.write(contentsOf: opt.weights.withUnsafeBytes { Data($0) })
                default:
                    guard let model = resident else { throw WorkerError.invalidRequest }
                    try await reply(model.evaluate(n, gradient: false))
                }
            }
        }
    }
}
