#!/usr/bin/env python3
"""Regression tests for the MGU22 focused climate payload extractor."""
import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "extract_mgu22_climate_payload.py"
SPEC = importlib.util.spec_from_file_location("extract_mgu22_climate_payload", TOOL)
extractor = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(extractor)


class RelevantPathTests(unittest.TestCase):
    def test_includes_climate_applet(self):
        self.assertTrue(extractor.relevant(
            "swfk/rootfs/usr/share/hmi/applet/car_climate/main.pba"
        ))

    def test_includes_climate_widgets(self):
        self.assertTrue(extractor.relevant(
            "swfk/rootfs/usr/share/hmi/data/ro/common/id8/widget/LT_Slider_ClimateMenu_8_2.pbw"
        ))

    def test_includes_button_bar_slider_without_climate_word(self):
        self.assertTrue(extractor.relevant(
            "swfk/rootfs/id8/widgetasset/deliveries/buttonbarslider/"
            "id8_button_bar_slider/widget.pbw"
        ))
        self.assertTrue(extractor.relevant(
            "swfk/rootfs/id8/widgetasset/deliveries/buttonbarslider/"
            "id8_button_bar_slider_background/meshes.res"
        ))

    def test_excludes_unrelated_id8_asset(self):
        self.assertFalse(extractor.relevant(
            "swfk/rootfs/id8/widgetasset/deliveries/progressbar/id8_progressbar/meshes.res"
        ))


class ArchiveExtractionTests(unittest.TestCase):
    def test_extracts_buttonbarslider_and_preserves_member_path(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "source.zip"
            output = root / "focused.zip"
            wanted = (
                "swfk/rootfs/id8/widgetasset/deliveries/buttonbarslider/"
                "id8_button_bar_slider/widget.pbw"
            )
            ignored = "swfk/rootfs/id8/widgetasset/deliveries/progressbar/other.bin"
            with zipfile.ZipFile(source, "w") as archive:
                archive.writestr(wanted, b"widget-data")
                archive.writestr(ignored, b"unrelated-data")

            count, total = extractor.extract(source, output)
            self.assertEqual(count, 1)
            self.assertEqual(total, len(b"widget-data"))
            with zipfile.ZipFile(output, "r") as archive:
                self.assertEqual(archive.namelist(), [wanted])
                self.assertEqual(archive.read(wanted), b"widget-data")


if __name__ == "__main__":
    unittest.main()
