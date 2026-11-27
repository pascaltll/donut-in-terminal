#define _DEFAULT_SOURCE

#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

enum {
    SCREEN_WIDTH = 80,
    SCREEN_HEIGHT = 22,
    BUFFER_SIZE = SCREEN_WIDTH * SCREEN_HEIGHT
};

static inline float fast_inv_sqrt(float number) {
    if (number <= 0.0f) {
        return 0.0f;
    }

    const float threehalfs = 1.5f;
    const float half = number * 0.5f;
    float y = number;

    uint32_t bits = 0;
    memcpy(&bits, &y, sizeof(bits));
    bits = 0x5f3759dfu - (bits >> 1);
    memcpy(&y, &bits, sizeof(y));

    y = y * (threehalfs - (half * y * y));
    return y;
}

static void render_frame(float angle_a, float angle_b, char *output, float *zbuffer) {
    memset(output, ' ', (size_t)BUFFER_SIZE);
    memset(zbuffer, 0, (size_t)BUFFER_SIZE * sizeof(float));

    const float sin_a = sinf(angle_a);
    const float cos_a = cosf(angle_a);
    const float sin_b = sinf(angle_b);
    const float cos_b = cosf(angle_b);

    /* Escala calibrada con fast_inv_sqrt para repartir mejor los tonos intermedios */
    const float light_weight = fast_inv_sqrt(2.0f) * 1.4142135f * 5.5f;
    const float lum_bias = 0.20f;

    static const char luminance_chars[] = ".,-~:;=!*#$@";
    const size_t num_chars = sizeof(luminance_chars) - 1;

    for (float theta = 0.0f; theta < 6.2831853f; theta += 0.07f) {
        const float sin_theta = sinf(theta);
        const float cos_theta = cosf(theta);

        for (float phi = 0.0f; phi < 6.2831853f; phi += 0.02f) {
            const float sin_phi = sinf(phi);
            const float cos_phi = cosf(phi);

            const float h = cos_theta + 2.0f;
            const float denom = sin_phi * h * sin_a + sin_theta * cos_a + 5.0f;
            if (denom <= 0.0001f) {
                continue;
            }
            const float inv_z = 1.0f / denom;

            const float t = sin_phi * h * cos_a - sin_theta * sin_a;
            const int xp = (int)(40.0f + 30.0f * inv_z * (cos_phi * h * cos_b - t * sin_b));
            const int yp = (int)(12.0f + 15.0f * inv_z * (cos_phi * h * sin_b + t * cos_b));

            if (xp > 0 && xp < SCREEN_WIDTH && yp > 0 && yp < SCREEN_HEIGHT) {
                const int idx = xp + SCREEN_WIDTH * yp;
                if (idx >= 0 && idx < BUFFER_SIZE) {
                    const size_t uidx = (size_t)idx;
                    if (inv_z > zbuffer[uidx]) {
                        zbuffer[uidx] = inv_z;

                        const float lum_raw =
                            (sin_theta * sin_a - cos_phi * cos_theta * cos_a) * cos_b
                            - cos_phi * cos_theta * sin_a
                            - sin_theta * cos_a
                            - cos_phi * sin_theta * sin_b
                            + lum_bias;

                        int lum_idx = (int)(lum_raw * light_weight);
                        if (lum_idx < 0) {
                            lum_idx = 0;
                        } else if ((size_t)lum_idx >= num_chars) {
                            lum_idx = (int)(num_chars - 1);
                        }

                        output[uidx] = luminance_chars[(size_t)lum_idx];
                    }
                }
            }
        }
    }

    printf("\x1b[H");
    for (size_t k = 0; k < (size_t)BUFFER_SIZE; k++) {
        putchar(output[k]);
        if ((k + 1) % (size_t)SCREEN_WIDTH == 0) {
            putchar('\n');
        }
    }
    fflush(stdout);
}

int main(void) {
    float angle_a = 0.0f;
    float angle_b = 0.0f;
    char output[BUFFER_SIZE];
    float zbuffer[BUFFER_SIZE];

    printf("\x1b[2J\x1b[?25l");
    fflush(stdout);

    for (;;) {
        render_frame(angle_a, angle_b, output, zbuffer);
        angle_a += 0.06f;
        angle_b += 0.03f;
        usleep(30000);
    }

    printf("\x1b[?25h");
    return 0;
}