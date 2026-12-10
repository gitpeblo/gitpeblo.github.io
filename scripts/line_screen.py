#!/usr/bin/env python3
"""Render smooth ink-and-paper line-screen portraits with Pillow and NumPy."""

import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageFilter, ImageOps


def read_luminance(path: Path, width: int | None) -> Image.Image:
    """Load an oriented raster image and treat transparent areas as paper."""
    with Image.open(path) as source:
        foreground = ImageOps.exif_transpose(source).convert("RGBA")
    if width is not None:
        height = max(1, round(foreground.height * width / foreground.width))
        foreground = foreground.resize((width, height), Image.Resampling.LANCZOS)
    paper = Image.new("RGBA", foreground.size, "white")
    return Image.alpha_composite(paper, foreground).convert("L")


def sample_bilinear(image: np.ndarray, x: np.ndarray, y: np.ndarray | float) -> np.ndarray:
    """Read an image at fractional coordinates without introducing stepped edges."""
    height, width = image.shape
    x = np.clip(x, 0, width - 1)
    y = np.clip(y, 0, height - 1)
    left, top = x.astype(np.intp), y.astype(np.intp)
    right, bottom = np.minimum(left + 1, width - 1), np.minimum(top + 1, height - 1)
    dx, dy = x - left, y - top
    upper = image[top, left] * (1 - dx) + image[top, right] * dx
    lower = image[bottom, left] * (1 - dx) + image[bottom, right] * dx
    return upper * (1 - dy) + lower * dy


def engraving_displacement(
    gray: Image.Image, spacing: float, sine: float, cosine: float,
    bend: float = 4, bend_smooth: float = 1.65,
) -> np.ndarray:
    """Use broad areas of light and shade as a smooth field to bend the lines."""
    relief = np.asarray(gray.filter(ImageFilter.GaussianBlur(radius=spacing * bend_smooth)), dtype=np.float32)
    slope_x = np.max(np.abs(np.diff(relief, axis=1)), initial=0)
    slope_y = np.max(np.abs(np.diff(relief, axis=0)), initial=0)
    normal_slope = abs(sine) * slope_x + abs(cosine) * slope_y

    # Limit compression to keep the warped lines ordered where tones change quickly.
    strength = bend * spacing / 255
    if normal_slope > 0:
        strength = min(strength, 0.72 / normal_slope)
    return (relief - relief.mean()) * strength


def line_screen(
    gray: Image.Image,
    spacing: float | None,
    angle: float,
    levels: int | None,
    gamma: float,
    ink: tuple[int, int, int],
    paper: tuple[int, int, int],
    engraved: bool = False,
    *,
    bend: float = 4,
    bend_smooth: float = 1.65,
    smooth: float = 0.18,
    tone_range: tuple[int, int] | None = None,
) -> Image.Image:
    """Turn source tones into tapered strokes with antialiased edges."""
    width, height = gray.size
    line_count = 104 if engraved else 80
    spacing = spacing if spacing is not None else max(2, min(gray.size) / line_count)
    luminance = np.asarray(gray.filter(ImageFilter.GaussianBlur(radius=spacing * smooth)))

    if tone_range is None:
        # Ignore isolated extrema and limit contrast stretching on low-detail images.
        shadow, highlight = np.percentile(luminance, (3, 97))
        strength = min(1, (highlight - shadow) / 128)
        shadow *= strength
        highlight = 255 - (255 - highlight) * strength
    else:
        shadow, highlight = tone_range

    radians = math.radians(angle % 180)
    sine, cosine = math.sin(radians), math.cos(radians)
    columns = np.arange(width, dtype=np.float64)
    center_x, center_y = (width - 1) / 2, (height - 1) / 2
    normal_columns = -sine * (columns - center_x)
    pixel_span = abs(sine) + abs(cosine)
    displacement = None
    if engraved and bend:
        displacement = engraving_displacement(gray, spacing, sine, cosine, bend, bend_smooth)
    pixels = np.empty((height, width), dtype=np.uint8)

    for row in range(height):
        phase = normal_columns + cosine * (row - center_y)
        if displacement is not None:
            phase += displacement[row]

        distance = phase - spacing * np.floor(phase / spacing + 0.5)
        offset = distance
        edge_span = pixel_span
        if displacement is not None:
            ahead = sample_bilinear(displacement, columns - sine, row + cosine)
            behind = sample_bilinear(displacement, columns + sine, row - cosine)
            slope = 1 + (ahead - behind) / 2
            offset = distance / slope

            # Refine the projected center before reading the tone for its stroke width.
            projected = sample_bilinear(displacement, columns + sine * offset, row - cosine * offset)
            offset += (distance - offset + projected - displacement[row]) / slope
            edge_span *= slope

        tone = sample_bilinear(luminance, columns + sine * offset, row - cosine * offset)

        darkness = np.clip((highlight - tone) / (highlight - shadow), 0, 1) ** gamma
        if levels is None:
            # Ease into highlights and shadows to form smooth tapers and paper gaps.
            width_fraction = 0.96 * darkness**2 * (3 - 2 * darkness)
        else:
            width_fraction = 0.08 + 0.84 * np.rint(darkness * (levels - 1)) / (levels - 1)
        half_width = spacing * width_fraction / 2

        # Blend ink and paper only for partial coverage at a stroke edge.
        lower_edge = np.maximum(distance - edge_span / 2, -half_width)
        upper_edge = np.minimum(distance + edge_span / 2, half_width)
        coverage = np.maximum(0, upper_edge - lower_edge) / edge_span
        pixels[row] = np.rint(15 * coverage)

    result = Image.fromarray(pixels)
    result.putpalette(np.linspace(paper, ink, 16).round().astype(np.uint8).ravel().tolist())
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Input raster image")
    parser.add_argument("output", type=Path, help="Output PNG")
    parser.add_argument("--engraved", action="store_true", help="Bend strokes around the shaded forms in the image")
    parser.add_argument("--bend", type=float, default=4, help="Engraved bend strength, in line spacings (default: 4)")
    parser.add_argument("--bend-smooth", type=float, default=1.65, help="Engraved curve smoothing, in line spacings (default: 1.65)")
    parser.add_argument("--smooth", type=float, default=0.18, help="Source tone smoothing, in line spacings (default: 0.18)")
    parser.add_argument("--tone-range", nargs=2, type=int, metavar=("BLACK", "WHITE"), help="Source black and white points, 0 to 255 (default: automatic)")
    parser.add_argument("--angle", type=float, default=0, help="Clockwise from horizontal in degrees (default: 0)")
    parser.add_argument("--spacing", type=float, help="Distance between line centers in output pixels (default: automatic)")
    parser.add_argument("--levels", type=int, help="Use this many discrete stroke widths (default: smooth)")
    parser.add_argument("--gamma", type=float, default=1, help="Values below 1 increase ink coverage (default: 1)")
    parser.add_argument("--width", type=int, help="Output width in pixels (default: input width)")
    parser.add_argument("--ink", default="#000000", help="Ink color (default: black)")
    parser.add_argument("--paper", default="#ffffff", help="Paper color (default: white)")
    args = parser.parse_args()

    if args.input.resolve() == args.output.resolve():
        parser.error("Choose an output path different from the source image.")
    if args.spacing is not None and (not math.isfinite(args.spacing) or args.spacing < 2):
        parser.error("--spacing must be at least 2 pixels.")
    if not math.isfinite(args.angle):
        parser.error("--angle must be finite.")
    if not math.isfinite(args.gamma) or args.gamma <= 0:
        parser.error("--gamma must be positive.")
    if args.levels is not None and args.levels < 2:
        parser.error("--levels must be at least 2.")
    if args.width is not None and args.width < 1:
        parser.error("--width must be positive.")
    for name in ("bend", "bend_smooth", "smooth"):
        value = getattr(args, name)
        if not math.isfinite(value) or value < 0:
            parser.error(f"--{name.replace('_', '-')} must be a nonnegative finite number.")
    if args.tone_range is not None:
        black, white = args.tone_range
        if not 0 <= black < white <= 255:
            parser.error("--tone-range requires 0 <= BLACK < WHITE <= 255.")

    try:
        gray = read_luminance(args.input, args.width)
        result = line_screen(
            gray, args.spacing, args.angle, args.levels, args.gamma,
            ImageColor.getcolor(args.ink, "RGB"), ImageColor.getcolor(args.paper, "RGB"),
            engraved=args.engraved,
            bend=args.bend,
            bend_smooth=args.bend_smooth,
            smooth=args.smooth,
            tone_range=tuple(args.tone_range) if args.tone_range is not None else None,
        )
        result.save(args.output, format="PNG", bits=4, optimize=True)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
