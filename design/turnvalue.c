/* The generated header holds the archived checkpoint in bias-first neuron order. */
#include "os_value.h"
#include "turnweights.h"
#include <math.h>

static const float *dense(const float *weights, const float *input, int width,
                          float *output, int size, int relu) {
    for (int i = 0; i < size; i++) {
        float sum = *weights++;
        for (int j = 0; j < width; j++) sum += input[j] * *weights++;
        output[i] = relu && sum < 0 ? 0 : sum;
    }
    return weights;
}

static V turn_score(V xs) {
    float inputs[985], first[64], second[32], result;
    for (int i = 0; i < 985; i++) {
        if (xs == V_NIL) fpr_cpanic("short turn-value observation");
        const V *fields = (const V *)((const char *)xs + 8);
        inputs[i] = (float)UNTAG(fields[0]) / 16;
        xs = fields[1];
    }
    if (xs != V_NIL) fpr_cpanic("long turn-value observation");
    const float *w = dense(turn_weights, inputs, 985, first, 64, 1);
    w = dense(w, first, 64, second, 32, 1);
    dense(w, second, 32, &result, 1, 0);
    return TAG((int)(fminf(1, fmaxf(-1, result)) * 100000));
}
FPR_FN(fpr_g_TurnValue_x2escore, turn_score, 1);
