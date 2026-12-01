#!/usr/bin/env python3
"""Tests for the RAMSES bitmap and generated-model PBW curve decoders."""
import importlib.util
import json
import struct
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bitmap = load_module("ramses_bitmap_decoder", "decode_ramses_27_bitmaps.py")
curves = load_module("pbw_curve_extractor", "extract_mgu_pbw_model_curves.py")


def varint(number):
    result = bytearray()
    while number > 0x7F:
        result.append((number & 0x7F) | 0x80)
        number >>= 7
    result.append(number)
    return bytes(result)


def field(number, wire, value):
    tag = varint((number << 3) | wire)
    if wire == 0:
        return tag + varint(value)
    if wire == 2:
        return tag + varint(len(value)) + value
    if wire == 5:
        return tag + value
    raise ValueError(wire)


def wrapper_string(value):
    return field(2, 2, value.encode("ascii"))


def vector(x, y):
    return field(1, 5, struct.pack("<f", x)) + field(2, 5, struct.pack("<f", y))


class BitmapDecoderTests(unittest.TestCase):
    def test_metadata_toc_hash_and_dimensions(self):
        toc = bytes.fromhex("00112233445566778899aabbccddeeff")
        record = bytearray(72)
        struct.pack_into("<I", record, 0, 0x30)
        record[24:40] = bytes.fromhex("ffeeddccbbaa99887766554433221100")
        record[40:56] = toc
        struct.pack_into("<III", record, 56, 321, 28, 3)
        record[68:72] = bytes([0, 1, 2, 3])
        parsed = bitmap.parse_bitmap_metadata(bytes(record), 0, toc)
        self.assertEqual((parsed["width"], parsed["height"], parsed["channels"]), (321, 28, 3))
        self.assertEqual(parsed["data_hash"], "ffeeddccbbaa99887766554433221100")

    def test_metadata_rejects_bad_toc_identity(self):
        record = bytearray(72)
        struct.pack_into("<I", record, 0, 0x30)
        with self.assertRaisesRegex(ValueError, "self-check"):
            bitmap.parse_bitmap_metadata(bytes(record), 0, b"X" * 16)

    def test_sidecar_ids_resolve_byte_order(self):
        toc = {"7766554433221100ffeeddccbbaa9988": 0}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bitmaps.res.ids"
            path.write_text("0x00112233445566778899aabbccddeeff WI_Texture2d1_bitmap\n")
            result = bitmap.semantic_ids(path, toc)
        self.assertEqual(result[0]["name"], "WI_Texture2d1_bitmap")


class ModelCurveExtractorTests(unittest.TestCase):
    def test_parse_generated_model_curve_record(self):
        key1 = field(1, 2, vector(0.19, 1.0))
        key1 += field(2, 2, vector(0.0, 0.0))
        key1 += field(3, 2, vector(0.1, 0.25))
        key2 = field(1, 2, vector(0.3915, 2.0))
        key2 += field(2, 2, vector(0.1, 0.25))
        key2 += field(3, 2, vector(0.0, 0.0))
        curve = field(1, 0, 3) + field(2, 2, key1) + field(2, 2, key2)
        record = field(1, 2, wrapper_string("ProgressValue_Colorfill"))
        record += field(2, 2, wrapper_string("Value"))
        record += field(3, 2, curve)
        pbw = field(1, 2, field(19, 2, record))

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "widget.pbw"
            path.write_bytes(pbw)
            result = curves.parse_pbw(path)

        self.assertEqual(result["curve_count"], 1)
        parsed = result["curves"][0]
        self.assertEqual(parsed["output_name"], "ProgressValue_Colorfill")
        self.assertEqual(parsed["input_references"], ["Value"])
        self.assertEqual(parsed["curve_node_type"], 3)
        self.assertAlmostEqual(parsed["keys"][0]["coordinate_output_input"][0], 0.19, places=6)
        self.assertEqual(parsed["keys"][1]["coordinate_output_input"][1], 2.0)
        self.assertAlmostEqual(parsed["keys"][1]["coordinate_output_input"][0], 0.3915, places=6)
        self.assertAlmostEqual(parsed["keys"][0]["outgoing_control_vector"][0], 0.1, places=6)
        self.assertAlmostEqual(parsed["keys"][0]["outgoing_control_vector"][1], 0.25, places=6)

    def test_committed_curve_data_has_five_positions(self):
        data = json.loads((ROOT / "research/buttonbarslider_model_curves.json").read_text())
        self.assertEqual(data["curve_count"], 8)
        by_name = {item["name"]: item for item in data["curves"]}
        for name in ("ProgressValue_Colorfill", "GlowProgressValue_colorfill"):
            keys = by_name[name]["keys"]
            self.assertEqual([item["input"] for item in keys], [1, 2, 3, 4, 5])
            self.assertAlmostEqual(keys[0]["output"], 0.19 if name == "ProgressValue_Colorfill" else 0.2, places=6)
            self.assertEqual(keys[-1]["output"], 1.0)


if __name__ == "__main__":
    unittest.main()
