"""Check the submitted card views locally before the Gemini request."""

import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


BACK_FEATURES_PATH = Path(__file__).with_name("pokemon_back_features.npz")


@lru_cache(maxsize=1)
def _back_features():
    # ORB features from the international and Japanese backs in evaluation
    # photos 2 and 4. The file contains coordinates and descriptors only.
    with np.load(BACK_FEATURES_PATH, allow_pickle=False) as data:
        return tuple((data[f"{style}_points"], data[f"{style}_descriptors"])
                     for style in ("international", "japanese"))


def _grayscale_preview(image: Image.Image, size: int) -> np.ndarray:
    preview = image.convert("L")
    preview.thumbnail((size, size), Image.Resampling.LANCZOS)
    return np.asarray(preview)


def _shows_card_back(gray: np.ndarray, mask: np.ndarray | None = None) -> bool:
    if min(gray.shape) < 64:
        return False
    if gray.shape[1] > gray.shape[0]:
        rotation = cv2.ROTATE_90_CLOCKWISE
        rotated_mask = cv2.rotate(mask, rotation) if mask is not None else None
        if _matches_back_features(cv2.rotate(gray, rotation), rotated_mask):
            return True
    return _matches_back_features(gray, mask)


def _matches_back_features(gray: np.ndarray, mask: np.ndarray | None) -> bool:
    """Match distinctive points across the international or Japanese back design."""
    detector = cv2.ORB_create(nfeatures=2000, fastThreshold=12)
    keypoints, descriptors = detector.detectAndCompute(gray, mask)
    if descriptors is None or len(descriptors) < 12:
        return False

    points = np.float32([keypoint.pt for keypoint in keypoints])
    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    for reference, reference_descriptors in _back_features():
        pairs = matcher.knnMatch(reference_descriptors, descriptors, k=2)
        matches = [best for best, next_best in pairs if best.distance < 0.8 * next_best.distance]
        if len(matches) < 12:
            continue

        source = reference[[match.queryIdx for match in matches]]
        target = points[[match.trainIdx for match in matches]]
        # Retain matches that agree on a single perspective transform.
        _, inliers = cv2.findHomography(source, target, cv2.RANSAC, 4.0)
        if inliers is None:
            continue
        matched = inliers.ravel().astype(bool)
        if matched.sum() < max(12, 0.25 * len(matches)):
            continue

        # Require matches spread across both dimensions of the reverse design.
        if min(np.ptp(source[matched], axis=0)) < 0.24:
            continue
        short, long = sorted(cv2.minAreaRect(target[matched])[1])
        if short >= max(24, 0.25 * long):
            return True
    return False


def _shows_card_face(gray: np.ndarray) -> bool:
    """Find broad, card-shaped faces in a photo intended to show only an edge."""
    if min(gray.shape) < 64:
        return False
    height, width = gray.shape
    size = max(gray.shape)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    for threshold in (20, 38, 64):
        edges = cv2.Canny(blurred, threshold, 2 * threshold)
        for gap in (5, 11, 19):
            closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, np.ones((gap, gap), np.uint8))
            contours, _ = cv2.findContours(closed, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
            for contour in contours:
                rect = cv2.minAreaRect(contour)
                (x, y), sides, _ = rect
                short, long = sorted(sides)
                if not (0.30 * size < long < 0.98 * size and 0.44 * long < short < 0.95 * long
                        and 0.18 * width < x < 0.82 * width and 0.18 * height < y < 0.82 * height):
                    continue
                if cv2.contourArea(contour) < 0.57 * short * long:
                    continue
                box = cv2.boxPoints(rect)
                if np.any(box < 0) or np.any(box > (width, height)):
                    continue
                hull = cv2.convexHull(contour)
                corners = cv2.approxPolyDP(hull, 0.04 * cv2.arcLength(hull, True), True)
                if len(corners) == 4 and cv2.contourArea(corners) > 0.72 * short * long:
                    return True
    return False


def _has_thin_profile(gray: np.ndarray) -> bool:
    """Look for a narrow, continuous strip, allowing sideways holds and bends."""
    if min(gray.shape) < 64:
        return False
    size = max(gray.shape)
    for oriented in (gray, cv2.rotate(gray, cv2.ROTATE_90_CLOCKWISE)):
        height, width = oriented.shape
        x0, x1 = round(0.22 * width), round(0.78 * width)
        y0, y1 = round(0.12 * height), round(0.88 * height)
        for angle in (0, -22, 22, 45):
            aligned = oriented
            if angle:
                rotation = cv2.getRotationMatrix2D((width / 2, height / 2), angle, 1)
                aligned = cv2.warpAffine(oriented, rotation, (width, height), borderMode=cv2.BORDER_REFLECT)
            center = cv2.GaussianBlur(aligned, (3, 9), 0)[y0:y1, x0:x1]
            for strip_width in (11, 23):
                horizontal = cv2.getStructuringElement(cv2.MORPH_RECT, (strip_width, 1))
                light = cv2.morphologyEx(center, cv2.MORPH_TOPHAT, horizontal)
                dark = cv2.morphologyEx(center, cv2.MORPH_BLACKHAT, horizontal)
                contrast = cv2.max(light, dark)
                for threshold in (18, 29, 9):
                    mask = cv2.inRange(contrast, threshold, 255)
                    closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((21, 3), np.uint8))
                    _, regions, stats, centers = cv2.connectedComponentsWithStats(closed)
                    for index, (x, y, span, length, _) in enumerate(stats[1:], 1):
                        if not (0.14 * size < length < 0.67 * height and span < 0.30 * length
                                and 2 < y and y + length < center.shape[0] - 2
                                and abs((centers[index, 0] + x0) / width - 0.5) < 0.15):
                            continue
                        area = np.s_[y:y + length, x:x + span]
                        # Check how much of the joined strip has original contrast evidence.
                        supported_rows = ((regions[area] == index) & (mask[area] > 0)).any(axis=1)
                        if supported_rows.mean() > 0.66:
                            return True
    return False


def photo_view_problems(
    front: Image.Image, corners: tuple[tuple[float, float], ...],
    back: Image.Image | None, side: Image.Image | None,
) -> list[str]:
    """Return retake guidance for views that fail their local appearance checks.

    The front must look like a broad face without the known reverse pattern.
    A supplied back must show that pattern, and a supplied side must show a
    narrow profile. These checks use shape and image features from each photo.
    """
    problems = []
    front_view = _grayscale_preview(front, 720)
    # Restrict reverse-pattern matching to the selected card on the front photo.
    mask = np.zeros(front_view.shape, np.uint8)
    scale = np.float32((front_view.shape[1] / front.width, front_view.shape[0] / front.height))
    cv2.fillConvexPoly(mask, np.round(np.float32(corners) * scale).astype(np.int32), 255)
    lengths = [math.dist(a, b) for a, b in zip(corners, corners[1:] + corners[:1])]
    short, long = sorted((sum(lengths[::2]), sum(lengths[1::2])))
    if _shows_card_back(front_view, mask):
        problems.append("Front photo shows the card back. Turn the card over to show the artwork and name.")
    else:
        front_profile = _grayscale_preview(front, 620)
        if short < 0.48 * long or (not _shows_card_face(front_profile) and _has_thin_profile(front_profile)):
            problems.append("Front photo must show the full face of the card. Photograph it straight on.")

    if back is not None and not _shows_card_back(_grayscale_preview(back, 720)):
        problems.append("Back photo could not be verified. Show the full Pokémon card back straight on.")

    if side is not None:
        side_view = _grayscale_preview(side, 620)
        if _shows_card_back(_grayscale_preview(side, 720)) or _shows_card_face(side_view):
            problems.append("Right-side photo shows a card face. Photograph the thin right edge at card level.")
        elif not _has_thin_profile(side_view):
            problems.append(
                "Right-side photo could not be verified. Center the thin edge against a plain contrasting background."
            )
    return problems
