import math

from PIL import Image, ImageChops, ImageFilter, ImageStat


def has_visible_outline(image: Image.Image, corners: tuple[tuple[float, float], ...]) -> bool:
    """Look for continuous visual evidence along each selected card edge."""
    scale = min(1.0, 960 / max(image.size))
    preview = image.resize(
        tuple(max(1, round(dimension * scale)) for dimension in image.size),
        Image.Resampling.BOX,
    )
    points = [(x * preview.width / image.width, y * preview.height / image.height)
              for x, y in corners]
    pixels = preview.load()
    for (x, y), (end_x, end_y) in zip(points, points[1:] + points[:1]):
        length = math.hypot(end_x - x, end_y - y)
        if length < 20:
            return False
        nx, ny = (y - end_y) / length, (end_x - x) / length
        tolerance = min(6, max(2, round(length * 0.015)))

        def sample(px, py):
            return pixels[
                min(preview.width - 1, max(0, round(px))),
                min(preview.height - 1, max(0, round(py))),
            ]

        transitions = []
        for index in range(24):
            t = (index + 1) / 25
            px, py = x + t * (end_x - x), y + t * (end_y - y)
            profile = [
                sample(px + offset * nx, py + offset * ny)
                for offset in range(-tolerance - 2, tolerance + 3)
            ]
            transitions.append(max((
                b - a
                for before, after in zip(profile, profile[4:])
                for a, b in zip(before, after)
            ), key=abs))

        def covers_side(supported, minimum, per_section):
            return sum(supported) >= minimum and all(
                sum(supported[start:start + 6]) >= per_section for start in range(0, 24, 6)
            )

        strong = covers_side([abs(change) >= 15 for change in transitions], 14, 2)
        # Faint edges need more continuous evidence in one direction.
        if not strong and not any(
            covers_side([direction * change >= 5 for change in transitions], 19, 4)
            for direction in (1, -1)
        ):
            return False
    return True


def detail_problem(grayscale: Image.Image, mask: Image.Image) -> str | None:
    fine = ImageChops.difference(grayscale, grayscale.filter(ImageFilter.GaussianBlur(1)))
    coarse = ImageChops.difference(grayscale, grayscale.filter(ImageFilter.GaussianBlur(3)))
    fine_detail = ImageStat.Stat(fine, mask).rms[0]
    coarse_detail = ImageStat.Stat(coarse, mask).rms[0]
    # Compare scales so strong but soft edges don't make a blurry image pass.
    if coarse_detail < 3 or fine_detail < 2 or fine_detail < 0.32 * coarse_detail:
        return "The card looks blurry or its details are unclear. Hold the camera steady and focus on the card."
    return None


def has_pixel_grid(card: Image.Image) -> bool:
    """Detect repeated block boundaries in the original pixel grid."""
    width, height = card.size
    crop_width, crop_height = min(384, width // 2), min(384, height // 2)
    if min(crop_width, crop_height) < 48:
        return False
    left, top = (width - crop_width) // 2, (height - crop_height) // 2
    pixels = card.crop((left, top, left + crop_width, top + crop_height)).convert("L").load()
    horizontal = [
        sum(abs(pixels[x, y] - pixels[x - 1, y]) for y in range(0, crop_height, 3))
        for x in range(1, crop_width)
    ]
    vertical = [
        sum(abs(pixels[x, y] - pixels[x, y - 1]) for x in range(0, crop_width, 3))
        for y in range(1, crop_height)
    ]

    def has_repeated_boundaries(profile, period, samples):
        phases = [profile[phase::period] for phase in range(period)]
        averages = [sum(phase) / len(phase) for phase in phases]
        strongest = averages.index(max(averages))
        peak = averages[strongest]
        baseline = (sum(averages) - peak) / (period - 1)
        boundaries = phases[strongest]
        # A few long printed lines can dominate an average without forming a grid.
        threshold = max(samples * 1.5, baseline * 2)
        return (
            peak >= 3.2 * max(1, baseline)
            and sum(value >= threshold for value in boundaries) >= max(5, len(boundaries) * 0.45)
        )

    return any(
        has_repeated_boundaries(horizontal, period, len(range(0, crop_height, 3)))
        and has_repeated_boundaries(vertical, period, len(range(0, crop_width, 3)))
        for period in range(2, 17)
    )
