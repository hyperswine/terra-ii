// macOS desktop benchmark probe. Sample the completed swap, without a GPU readback.
#include <GLFW/glfw3.h>
#include <stdio.h>
#include <time.h>
#include <unistd.h>

static void measure(GLFWwindow *window) {
    static FILE *out;
    static int step;
    glfwSwapBuffers(window);
    unsigned long long now = clock_gettime_nsec_np(CLOCK_UPTIME_RAW);
    if (!out) out = fopen("presents.bin", "wb");
    if (out) fwrite(&now, sizeof(now), 1, out);
    if (access("resize-window", F_OK) == 0) {
        int width = 1920 - 32 * (++step);
        glfwSetWindowSize(window, width, width * 9 / 16);
        if (step == 20) {
            unlink("resize-window");
            step = 0;
        }
    }
}
__attribute__((used)) static struct { void *replacement, *original; } hook
    __attribute__((section("__DATA,__interpose"))) = {(void *)measure, (void *)glfwSwapBuffers};
