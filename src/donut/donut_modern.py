"""Toroide 3D rotatorio renderizado en terminal mediante caracteres ASCII."""

from __future__ import annotations

import math
import sys
import time
from typing import Final

SCREEN_WIDTH: Final[int] = 80
SCREEN_HEIGHT: Final[int] = 22
BUFFER_SIZE: Final[int] = SCREEN_WIDTH * SCREEN_HEIGHT

SHADING_RAMP: Final[str] = ".,-~:;=!*#$@"
LUMINANCE_SCALE: Final[float] = 5.5
LUMINANCE_BIAS: Final[float] = 0.20

THETA_STEP: Final[float] = 0.07
PHI_STEP: Final[float] = 0.02
TWO_PI_APPROX: Final[float] = 6.28

ANGLE_A_STEP: Final[float] = 0.04
ANGLE_B_STEP: Final[float] = 0.02
FRAME_INTERVAL_SEC: Final[float] = 0.03

CLEAR_SCREEN_SEQ: Final[str] = "\x1b[2J"
HOME_CURSOR_SEQ: Final[str] = "\x1b[H"


def inverse_sqrt(value: float) -> float:
    """Devuelve 1 / sqrt(value) de forma segura para entradas positivas."""
    if value <= 0.0:
        return 0.0
    return 1.0 / math.sqrt(value)


def render_torus_frame(angle_a: float, angle_b: float) -> str:
    """Calcula un fotograma completo con z-buffer y sombreado por luminancia."""
    sin = math.sin
    cos = math.cos
    max_shade_idx = len(SHADING_RAMP) - 1
    bias_offset = LUMINANCE_BIAS * 10.0

    cos_a = cos(angle_a)
    sin_a = sin(angle_a)
    cos_b = cos(angle_b)
    sin_b = sin(angle_b)

    glyph_buffer = [" "] * BUFFER_SIZE
    depth_buffer = [0.0] * BUFFER_SIZE

    theta = 0.0
    while theta < TWO_PI_APPROX:
        cos_theta = cos(theta)
        sin_theta = sin(theta)
        circle_radius_offset = cos_theta + 2.0

        phi = 0.0
        while phi < TWO_PI_APPROX:
            sin_phi = sin(phi)
            cos_phi = cos(phi)

            depth_denom = sin_phi * circle_radius_offset * sin_a + sin_theta * cos_a + 5.0
            inv_depth = inverse_sqrt(depth_denom * depth_denom)

            vertical_term = sin_phi * circle_radius_offset * cos_a - sin_theta * sin_a

            proj_x = int(
                40.0
                + 30.0
                * inv_depth
                * (cos_phi * circle_radius_offset * cos_b - vertical_term * sin_b)
            )
            proj_y = int(
                12.0
                + 15.0
                * inv_depth
                * (cos_phi * circle_radius_offset * sin_b + vertical_term * cos_b)
            )

            if 0 <= proj_x < SCREEN_WIDTH and 0 <= proj_y < SCREEN_HEIGHT:
                cell_idx = proj_x + SCREEN_WIDTH * proj_y
                if inv_depth > depth_buffer[cell_idx]:
                    depth_buffer[cell_idx] = inv_depth

                    raw_luminance = (
                        (cos_phi * sin_theta - sin_phi * cos_theta * cos_a) * cos_b
                        - sin_phi * cos_theta * sin_a
                        - cos_theta * sin_phi
                        + cos_phi * sin_theta * sin_a
                    ) * LUMINANCE_SCALE + bias_offset

                    shade_idx = max(0, min(max_shade_idx, int(raw_luminance)))
                    glyph_buffer[cell_idx] = SHADING_RAMP[shade_idx]

            phi += PHI_STEP

        theta += THETA_STEP

    rows = [
        "".join(glyph_buffer[row * SCREEN_WIDTH : (row + 1) * SCREEN_WIDTH])
        for row in range(SCREEN_HEIGHT)
    ]
    return HOME_CURSOR_SEQ + "\n".join(rows) + "\n"


def run_animation() -> None:
    """Inicia la animación continua en la salida estándar."""
    sys.stdout.write(CLEAR_SCREEN_SEQ)
    sys.stdout.flush()

    angle_a = 0.0
    angle_b = 0.0

    try:
        while True:
            sys.stdout.write(render_torus_frame(angle_a, angle_b))
            sys.stdout.flush()
            angle_a += ANGLE_A_STEP
            angle_b += ANGLE_B_STEP
            time.sleep(FRAME_INTERVAL_SEC)
    except KeyboardInterrupt:
        sys.stdout.write("\n")
        sys.stdout.flush()


if __name__ == "__main__":
    run_animation()
