// macOS desktop benchmark probe. Sample the completed swap, without a GPU readback.
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <stdio.h>
#include <stdlib.h>
#define GL_SILENCE_DEPRECATION
#include <OpenGL/gl3.h>
#include <time.h>
#include <unistd.h>

static void capture_crop(const char *name, int x, int y, int width, int height) {
    size_t size = (size_t)width * height * 4;
    unsigned char *rgba = malloc(size);
    FILE *out = fopen(name, "wb");
    if (!out || !rgba) abort();
    glReadPixels(x, y, width, height, GL_RGBA, GL_UNSIGNED_BYTE, rgba);
    fwrite(rgba, 1, size, out);
    fclose(out);
    free(rgba);
}

static void measure(GLFWwindow *window) {
    static FILE *out;
    static int step;
    if (access("capture-cards", F_OK) == 0) {
        int w, h;
        glfwGetFramebufferSize(window, &w, &h);
        capture_crop("hand.rgb", w*8/100, h*6/100, w*84/100, h*20/100);
        capture_crop("preview.rgb", w*74/100, h*49/100, w*19/100, h*33/100);
        unlink("capture-cards");
    }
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
