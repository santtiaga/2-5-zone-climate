import unittest

from tools.decode_ramses_27_mipmap_bitmaps import mip_dimensions, rgba_mip_prefix


class Ramses27MipmapBitmapTests(unittest.TestCase):
    def test_square_full_mipmap_chain(self):
        levels = mip_dimensions(960, 960)
        self.assertEqual(len(levels), 10)
        self.assertEqual(levels[0], (960, 960))
        self.assertEqual(levels[-1], (1, 1))
        self.assertEqual(rgba_mip_prefix(4 * sum(w * h for w, h in levels), 960, 960), levels)

    def test_single_level_is_valid_prefix(self):
        self.assertEqual(rgba_mip_prefix(512 * 512 * 4, 512, 512), [(512, 512)])

    def test_partial_chain_is_detected(self):
        levels = mip_dimensions(320, 260)
        expected = levels[:3]
        size = 4 * sum(w * h for w, h in expected)
        self.assertEqual(rgba_mip_prefix(size, 320, 260), expected)

    def test_non_rgba_or_unmatched_payload_is_unresolved(self):
        self.assertIsNone(rgba_mip_prefix(12345, 960, 960))
        self.assertIsNone(rgba_mip_prefix(5 * 960 * 960, 960, 960))


if __name__ == "__main__":
    unittest.main()
