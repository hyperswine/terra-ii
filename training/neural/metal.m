#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <math.h>

// stdin: 545 float32 weights, then batches of uint32 count + normalized rows.
// stdout: one readiness byte followed by count float32 scores per submission.
// Same binary protocol gives the CPU control identical handoff costs.
static int cpu(void) {
    float w[545], x[32];
    if (fread(w, sizeof(float), 545, stdin) != 545) return 2;
    putchar('R'); fflush(stdout);
    uint32_t n;
    while (fread(&n, sizeof(n), 1, stdin) == 1) {
        if (!n || n > 1024) return 2;
        for (uint32_t i = 0; i < n; ++i) {
            if (fread(x, sizeof(float), 32, stdin) != 32) return 2;
            float result = w[528];
            for (int h = 0; h < 16; ++h) {
                float sum = w[h * 33];
                for (int j = 0; j < 32; ++j) sum += x[j] * w[h * 33 + j + 1];
                result += fmaxf(sum, 0) * w[529 + h];
            }
            if (fwrite(&result, sizeof(float), 1, stdout) != 1) return 2;
        }
        if (fflush(stdout)) return 2;
    }
    return ferror(stdin) ? 2 : 0;
}
int main(int argc, const char **argv) {
    @autoreleasepool {
        if (argc != 2) return 2;
        if (!strcmp(argv[1], "cpu")) return cpu();
        id<MTLDevice> device = MTLCreateSystemDefaultDevice();
        if (!device) { fprintf(stderr, "No Metal device available\n"); return 1; }
        NSError *error = nil;
        NSString *source = [NSString stringWithContentsOfFile:@(argv[1])
                                      encoding:NSUTF8StringEncoding error:&error];
        id<MTLLibrary> library = source ? [device newLibraryWithSource:source options:nil error:&error] : nil;
        id<MTLFunction> function = [library newFunctionWithName:@"score"];
        id<MTLComputePipelineState> pipeline = function ?
            [device newComputePipelineStateWithFunction:function error:&error] : nil;
        if (!pipeline) { NSLog(@"Failed to load scoring pipeline: %@", error); return 1; }
        id<MTLCommandQueue> queue = [device newCommandQueue];
        id<MTLBuffer> weights = [device newBufferWithLength:545*sizeof(float) options:MTLResourceStorageModeShared];
        id<MTLBuffer> inputs = [device newBufferWithLength:1024*32*sizeof(float) options:MTLResourceStorageModeShared];
        id<MTLBuffer> outputs = [device newBufferWithLength:1024*sizeof(float) options:MTLResourceStorageModeShared];
        if (!queue || !weights || !inputs || !outputs || fread(weights.contents, sizeof(float), 545, stdin) != 545) return 2;
        fprintf(stderr, "Metal device: %s\n", device.name.UTF8String);
        putchar('R'); fflush(stdout);
        uint32_t n;
        while (fread(&n, sizeof(n), 1, stdin) == 1) @autoreleasepool {
            if (!n || n > 1024 || fread(inputs.contents, sizeof(float)*32, n, stdin) != n) return 2;
            id<MTLCommandBuffer> cmd = [queue commandBuffer];
            id<MTLComputeCommandEncoder> enc = [cmd computeCommandEncoder];
            [enc setComputePipelineState:pipeline];
            [enc setBuffer:inputs offset:0 atIndex:0];
            [enc setBuffer:weights offset:0 atIndex:1];
            [enc setBuffer:outputs offset:0 atIndex:2];
            [enc dispatchThreads:MTLSizeMake(n,1,1)
              threadsPerThreadgroup:MTLSizeMake(MIN(n,pipeline.threadExecutionWidth),1,1)];
            [enc endEncoding];
            [cmd commit];
            [cmd waitUntilCompleted];
            if (cmd.status != MTLCommandBufferStatusCompleted) { NSLog(@"%@", cmd.error); return 1; }
            if (fwrite(outputs.contents, sizeof(float), n, stdout) != n || fflush(stdout)) return 2;
        }
        return ferror(stdin) ? 2 : 0;
    }
}
