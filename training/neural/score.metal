#include <metal_stdlib>
using namespace metal;

// One thread scores one candidate. Parameters are 16 rows of [bias, 32 weights]
// followed by [output bias, 16 output weights].
kernel void score(device const float *inputs [[buffer(0)]],
                  constant float *params [[buffer(1)]],
                  device float *scores [[buffer(2)]],
                  uint row [[thread_position_in_grid]]) {
    float result = params[528];
    for (uint h = 0; h < 16; ++h) {
        constant float *weights = params + h * 33;
        float sum = weights[0];
        for (uint j = 0; j < 32; ++j)
            sum += inputs[row * 32 + j] * weights[j + 1];
        result += max(sum, 0.0f) * params[529 + h];
    }
    scores[row] = result;
}
