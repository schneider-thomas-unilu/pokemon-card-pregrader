import random
import unittest

from PIL import Image, ImageDraw, ImageFilter

from app.backend.services.photo_quality import detail_problem, has_pixel_grid, has_visible_outline


class PhotoQualityTests(unittest.TestCase):
    def test_outline_accepts_faint_edges_with_consistent_direction(self):
        photo = Image.new("RGB", (580, 740), (185, 185, 185))
        corners = ((100, 100), (480, 100), (480, 640), (100, 640))
        draw = ImageDraw.Draw(photo)
        draw.rectangle((100, 100, 480, 640), fill=(192, 192, 192))
        self.assertTrue(has_visible_outline(photo, corners))
        draw.rectangle((70, 260, 145, 460), fill=(185, 185, 185))
        self.assertFalse(has_visible_outline(photo, corners))

    def test_pixel_grid_detects_upscaled_pixels_but_not_printed_lines(self):
        rng = random.Random(42)
        small = Image.new("L", (80, 100))
        small.putdata([rng.randrange(256) for _ in range(80 * 100)])
        pixelated = small.resize((320, 400), Image.Resampling.NEAREST)
        self.assertTrue(has_pixel_grid(pixelated))

        printed = Image.new("L", (320, 400), 220)
        draw = ImageDraw.Draw(printed)
        for y in range(20, 380, 15):
            draw.rectangle((70, y, 250, y + 3), fill=25)
        self.assertFalse(has_pixel_grid(printed))

    def test_focus_rejects_soft_but_high_contrast_edges(self):
        card = Image.new("L", (320, 440), 215)
        draw = ImageDraw.Draw(card)
        for y in range(25, 420, 22):
            draw.rectangle((40, y, 280, y + 8), fill=25)
        mask = Image.new("L", card.size, 255)
        self.assertIsNone(detail_problem(card, mask))
        self.assertIn("blurry", detail_problem(card.filter(ImageFilter.GaussianBlur(3)), mask))

    def test_outline_requires_edges_to_be_visible_in_each_section(self):
        photo = Image.new("RGB", (580, 740), "navy")
        corners = ((100, 100), (480, 100), (480, 640), (100, 640))
        draw = ImageDraw.Draw(photo)
        draw.rectangle((100, 100, 480, 640), fill="gold")
        self.assertTrue(has_visible_outline(photo, corners))
        draw.rectangle((70, 260, 145, 460), fill="gray")
        self.assertFalse(has_visible_outline(photo, corners))
