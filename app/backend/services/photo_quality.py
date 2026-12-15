"""Local photo checks that produce retake guidance before a model request."""

import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageStat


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

        # Sample across the edge at small offsets to allow for imprecise landmarks.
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
    """Use detail at two blur scales to estimate whether the card is in focus."""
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

    # Pixelation produces a repeating grid with the same period in both axes.
    return any(
        has_repeated_boundaries(horizontal, period, len(range(0, crop_height, 3)))
        and has_repeated_boundaries(vertical, period, len(range(0, crop_width, 3)))
        for period in range(2, 17)
    )


def photo_quality_problems(
    image: Image.Image, corners: tuple[tuple[float, float], ...] | None = None
) -> list[str]:
    """Return retake reasons for the marked card, or the whole photo without landmarks.

    Landmarks enable the perimeter and card-size checks and restrict lighting
    and focus measurements to the card interior.
    """
    reasons = []
    if min(image.size) < 300 or max(image.size) < 400:
        reasons.append("Use a higher-resolution photo (at least 300 × 400 pixels).")

    if corners:
        # Leave room to see the card perimeter and its rounded corners.
        margin = max(2, min(image.size) * 0.01)
        if any(
            not (margin <= x <= image.width - margin and margin <= y <= image.height - margin)
            for x, y in corners
        ):
            reasons.append(
                "The selected card outline is too close to the photo edge. "
                "Retake the photo with all four corners and edges visible and space around the card."
            )
            return reasons

        left = math.floor(min(x for x, _ in corners))
        top = math.floor(min(y for _, y in corners))
        right = math.ceil(max(x for x, _ in corners))
        bottom = math.ceil(max(y for _, y in corners))
        card = image.crop((left, top, right, bottom))
        edges = [math.dist(a, b) for a, b in zip(corners, corners[1:] + corners[:1])]
        short_side, long_side = sorted((min(edges[::2]), min(edges[1::2])))
        if short_side < 240 or long_side < 320:
            reasons.append(
                "The card occupies too few pixels. Move closer and keep the full card in frame."
            )
        if not has_visible_outline(image, corners):
            reasons.append(
                "The full card outline could not be verified. Keep every edge and corner "
                "visible against a contrasting background, and check the selected corners."
            )
    else:
        card = image.copy()

    original_width, original_height = card.size
    if min(card.size) < 5:
        return reasons + ["Move closer so the entire card fills more of the photo."]
    # Check for a pixel grid before resizing can smooth away block boundaries.
    if has_pixel_grid(card):
        reasons.append("The card looks pixelated. Use the original photo at full resolution.")
    card.thumbnail((512, 512), Image.Resampling.LANCZOS)
    mask = Image.new("L", card.size, 255 if corners is None else 0)
    if corners:
        ImageDraw.Draw(mask).polygon(
            [
                ((x - left) * card.width / original_width, (y - top) * card.height / original_height)
                for x, y in corners
            ],
            fill=255,
        )

    # Exclude the outline and filter borders so background detail cannot hide blur.
    mask = mask.filter(ImageFilter.MinFilter(5))
    mask.paste(0, (0, 0, card.width, 2))
    mask.paste(0, (0, card.height - 2, card.width, card.height))
    mask.paste(0, (0, 0, 2, card.height))
    mask.paste(0, (card.width - 2, 0, card.width, card.height))
    card_pixels = mask.histogram()[255]
    if not card_pixels:
        return reasons + ["Move closer so the entire card fills more of the photo."]

    grayscale = card.convert("L")
    mean_luminance = ImageStat.Stat(grayscale, mask).mean[0]
    if mean_luminance < 12:
        reasons.append("The card is too dark; use brighter, even lighting.")
    elif mean_luminance > 245:
        reasons.append("The card is overexposed; reduce glare and use softer lighting.")
    else:
        reasons.extend(_reflection_reasons(card, mask, card_pixels))

    if problem := detail_problem(grayscale, mask):
        reasons.append(problem)
    return reasons


def _reflection_reasons(card: Image.Image, mask: Image.Image, card_pixels: int) -> list[str]:
    # Reflections that wash out detail often clip all three color channels.
    red, green, blue = card.convert("RGB").split()
    highlights = ImageChops.darker(ImageChops.darker(red, green), blue)
    clipped = highlights.point([0] * 250 + [255] * 6).filter(ImageFilter.MinFilter(3))
    clipped = ImageChops.multiply(clipped, mask)
    clipped_pixels = clipped.histogram()[255]
    if clipped_pixels >= 0.08 * card_pixels:
        return ["A bright reflection covers a large part of the card. Tilt the card or use diffuse lighting."]

    # Overlapping windows catch small hotspots that straddle a tile boundary.
    window = max(8, round(min(card.size) * 0.15))
    step = window // 2
    for top in range(0, card.height - window + 1, step):
        for left in range(0, card.width - window + 1, step):
            box = (left, top, left + window, top + window)
            if clipped.crop(box).histogram()[255] >= 0.45 * window**2:
                return ["A local glare spot obscures part of the card. Change the angle or turn off the flash."]
    return []
