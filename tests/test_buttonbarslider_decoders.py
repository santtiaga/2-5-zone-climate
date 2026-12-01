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


def pb_field(number, wire, value):
    tag = varint((number << 3) | wire)
    if wire == 0:
        return tag + varint(value)
    if wire == 2:
        return tag + varint(len(value)) + value
    if wire == 5:
        return tag + value
    raise ValueError(wire)


def wrapper_string(value):
    return pb_field(2, 2, value.encode("ascii"))


def vector(x, y):
    return pb_field(1, 5, struct.pack("<f", x)) + pb_field(2, 5, struct.pack("<f", y))


def make_bitmap_resource():
    """Build one valid compact RAMSES RGB bitmap resource with a 2x1 payload."""
    sidecar_id = "00112233445566778899aabbccddeeff"
    printed_id = bytes.fromhex(sidecar_id)
    toc_hash = printed_id[:8][::-1] + printed_id[8:][::-1]
    data_hash = bytes.fromhex("ffeeddccbbaa99887766554433221100")
    raw = bytes([10, 20, 30, 40, 50, 60])

    preamble = b"[RamsesVersion:27.0.140]\n[GitHash:30966]\n"
    pre_end = len(preamble)
    toc_base = pre_end + 24
    metadata_offset = toc_base + 24
    index_offset = metadata_offset + 72
    payload_offset = index_offset + 4 + 36
    payload_header = (
        struct.pack("<IIIII", 3, 0, 1, 0, len(raw))
        + b"\x00" * 4
        + struct.pack("<II", 2, 1)
        + b"\x00" * 17
    )
    assert len(payload_header) == 49
    payload_record_size = len(payload_header) + len(raw)

    header = preamble + struct.pack("<QQQ", 57, index_offset, 1)
    toc = struct.pack("<16sQ", toc_hash, metadata_offset)
    metadata = (
        struct.pack("<QQQ", 48, 0, 0)
        + data_hash
        + toc_hash
        + struct.pack("<III", 2, 1, 0)
        + bytes([0, 1, 2, 3])
    )
    assert len(metadata) == 72
    descriptor = (
        struct.pack("<I", 1)
        + struct.pack("<I", 3)
        + data_hash
        + struct.pack("<IIII", len(raw), 0, payload_offset, payload_record_size)
    )
    return header + toc + metadata + descriptor + payload_header + raw, (
        f"0x{sidecar_id} WI_Texture2d1_bitmap\n"
    ), raw


class BitmapDecoderTests(unittest.TestCase):
    def test_synthetic_rgb_bitmap_decode(self):
        resource, ids, expected_raw = make_bitmap_resource()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "bitmaps.res"
            sidecar = root / "bitmaps.res.ids"
            out = root / "decoded"
            source.write_bytes(resource)
            sidecar.write_text(ids, encoding="utf-8")
            result = bitmap.decode(source, sidecar, out)
            item = result["bitmaps"][0]
            self.assertEqual(item["toc_index"], 0)
            self.assertEqual(item["data_index"], 0)
            self.assertEqual(item["name"], "WI_Texture2d1_bitmap")
            self.assertEqual((item["width"], item["height"], item["decoded_mode"]), (2, 1, "RGB"))
            self.assertEqual(item["decoded_sha256"], __import__("hashlib").sha256(expected_raw).hexdigest())
            self.assertTrue((out / item["raw_file"]).is_file())
            self.assertTrue((out / item["png_file"]).is_file())

    def test_semantic_ids_reject_unknown_toc(self):
        with tempfile.TemporaryDirectory() as temp:
            sidecar = Path(temp) / "bitmaps.res.ids"
            sidecar.write_text("0x00112233445566778899aabbccddeeff WI_Texture2d1_bitmap\n")
            with self.assertRaisesRegex(ValueError, "no TOC hash"):
                bitmap.semantic_ids(sidecar, {})


class ModelCurveExtractorTests(unittest.TestCase):
    def test_parse_generated_model_curve_record(self):
        key1 = pb_field(1, 2, vector(0.19, 1.0))
        key1 += pb_field(2, 2, vector(0.0, 0.0))
        key1 += pb_field(3, 2, vector(0.1, 0.25))
        key2 = pb_field(1, 2, vector(0.3915, 2.0))
        key2 += pb_field(2, 2, vector(0.1, 0.25))
        key2 += pb_field(3, 2, vector(0.0, 0.0))
        curve = pb_field(1, 0, 3) + pb_field(2, 2, key1) + pb_field(2, 2, key2)
        record = pb_field(1, 2, wrapper_string("ProgressValue_Colorfill"))
        record += pb_field(2, 2, wrapper_string("Value"))
        record += pb_field(3, 2, curve)
        pbw = pb_field(1, 2, pb_field(19, 2, record))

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
            self.assertEqual([item[1] for item in keys], [1, 2, 3, 4, 5])
            expected_first = 0.19 if name == "ProgressValue_Colorfill" else 0.2
            self.assertAlmostEqual(keys[0][0], expected_first, places=6)
            self.assertEqual(keys[-1][0], 1.0)


if __name__ == "__main__":
    unittest.main()
