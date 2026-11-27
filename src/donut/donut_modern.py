from __future__ import annotations

import math
import struct
import sys
import time

SCREEN_WIDTH = 80
SCREEN_HEIGHT = 22
BUFFER_SIZE = SCREEN_WIDTH * SCREEN_HEIGHT
LUMINANCE_CHARS = ".,-~:;=!*#$@"
FRAME_DELAY_SECONDS = 0.03


def fast_inv_sqrt(number: float) -> float:
    """Aproximación de 1 / sqrt(number) estilo Quake III sobre IEEE 754 float32."""
    if number <= 0.0:
        return 0.0

    val = float(number)
    threehalfs = 1.5
    half = 0.5 * val

    bits = struct.unpack("<I", struct.pack("<f", val))[0]
    bits = 0x5F3759DF - (bits >> 1)
    y = struct.unpack("<f", struct.pack("<I", bits & 0xFFFFFFFF))[0]

    y = y * (threehalfs - (half * y * y))
    return float(y)


def render_frame(
    angle_a: float,
    angle_b: float,
    output: list[str],
    zbuffer: list[float],
) -> None:
    """Renderiza un frame del toro con un gradiente de caracteres más progresivo."""
    for i in range(BUFFER_SIZE):
        output[i] = " "
        zbuffer[i] = 0.0

    sin_a = math.sin(angle_a)
    cos_a = math.cos(angle_a)
    sin_b = math.sin(angle_b)
    cos_b = math.cos(angle_b)

    light_weight = fast_inv_sqrt(2.0) * math.sqrt(2.0) * 5.5
    lum_bias = 0.20
    num_chars = len(LUMINANCE_CHARS)

    theta = 0.0
    while theta < math.tau:
        sin_theta = math.sin(theta)
        cos_theta = math.cos(theta)
        h = cos_theta + 2.0

        phi = 0.0
        while phi < math.tau:
            sin_phi = math.sin(phi)
            cos_phi = math.cos(phi)

            denom = sin_phi * h * sin_a + sin_theta * cos_a + 5.0
            if denom > 1e-4:
                inv_z = 1.0 / denom
                t = sin_phi * h * cos_a - sin_theta * sin_a

                xp = int(40.0 + 30.0 * inv_z * (cos_phi * h * cos_b - t * sin_b))
                yp = int(12.0 + 15.0 * inv_z * (cos_phi * h * sin_b + t * cos_b))

                if 0 < xp < SCREEN_WIDTH and 0 < yp < SCREEN_HEIGHT:
                    idx = xp + SCREEN_WIDTH * yp
                    if 0 <= idx < BUFFER_SIZE and inv_z > zbuffer[idx]:
                        zbuffer[idx] = inv_z

                        lum_raw = (
                            (sin_theta * sin_a - cos_phi * cos_theta * cos_a) * cos_b
                            - cos_phi * cos_theta * sin_a
                            - sin_theta * cos_a
                            - cos_phi * sin_theta * sin_b
                            + lum_bias
                        )

                        lum_idx = int(lum_raw * light_weight)
                        if lum_idx < 0:
                            lum_idx = 0
                        elif lum_idx >= num_chars:
                            lum_idx = num_chars - 1

                        output[idx] = LUMINANCE_CHARS[lum_idx]

            phi += 0.02
        theta += 0.07

    lines = [
        "".join(output[row * SCREEN_WIDTH : (row + 1) * SCREEN_WIDTH])
        for row in range(SCREEN_HEIGHT)
    ]
    sys.stdout.write("\x1b[H" + "\n".join(lines) + "\n")
    sys.stdout.flush()


def main() -> None:
    angle_a = 0.0
    angle_b = 0.0
    output = [" "] * BUFFER_SIZE
    zbuffer = [0.0] * BUFFER_SIZE

    sys.stdout.write("\x1b[2J\x1b[?25l")
    sys.stdout.flush()

    try:
        while True:
            render_frame(angle_a, angle_b, output, zbuffer)
            angle_a += 0.06
            angle_b += 0.03
            time.sleep(FRAME_DELAY_SECONDS)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[?25h\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()