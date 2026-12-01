import importlib.util
import struct
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).parents[1] / "tools" / "extract_mgu_pbw_curves.py"
spec = importlib.util.spec_from_file_location("extract_mgu_pbw_curves", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)


def varint(value):
    out = bytearray()
    while value > 0x7F:
        out.append((value & 0x7F) | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def tag(number, wire):
    return varint((number << 3) | wire)


def vfield(number, value):
    return tag(number, 0) + varint(value)


def bfield(number, payload):
    return tag(number, 2) + varint(len(payload)) + payload


def f32(number, value):
    return tag(number, 5) + struct.pack("<f", value)


def point(output, input_value):
    return bfield(1, bfield(1, f32(3, output)) + f32(2, input_value))


def tangent(code, delta_output=None, delta_input=None):
    body = vfield(1, code)
    if code == 2:
        body += bfield(2, bfield(1, f32(3, delta_output)) + f32(2, delta_input))
    return body


def key(output, input_value, tangent_type, handle=None):
    delta = handle or (0.0, 0.0)
    return (bfield(1, point(output, input_value))
            + bfield(2, tangent(tangent_type, *delta))
            + bfield(3, tangent(tangent_type, *delta)))


def curve(name, input_source, tangent_type):
    if tangent_type == 2:
        first = key(0.0, 0.0, 2, (0.5, 0.5))
        second = key(1.0, 1.0, 2, (0.5, 0.5))
    else:
        first = key(0.0, 0.0, 1)
        second = key(1.0, 1.0, 1)
    name_ref = bfield(1, bfield(2, name.encode()))
    input_ref = bfield(2, bfield(1, bfield(2, input_source.encode())))
    payload = vfield(1, 3) + bfield(2, first) + bfield(2, second)
    return bfield(1, name_ref) + bfield(2, input_ref) + bfield(3, payload)


class TestCurveParser(unittest.TestCase):
    def test_extracts_type2_curve_and_nested_node_input(self):
        record = curve("glow_rotateX", "revolvedSurface1_rotateX1", 2)
        pbw = bfield(1, bfield(19, record))
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "widget.pbw"
            src.write_bytes(pbw)
            result = module.extract(src)
        item = result["curves"]["glow_rotateX"]
        self.assertEqual(item["input"], "revolvedSurface1_rotateX1")
        self.assertEqual(item["tangent_type_id"], 2)
        self.assertEqual(item["keys"][0]["point"], [0.0, 0.0])
        self.assertEqual(item["keys"][0]["out_handle"], [0.5, 0.5])

    def test_extracts_type1_point_only_curve(self):
        record = curve("move_Z", "SizeX", 1)
        pbw = bfield(1, bfield(19, record))
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "widget.pbw"
            src.write_bytes(pbw)
            result = module.extract(src)
        item = result["curves"]["move_Z"]
        self.assertEqual(item["input"], "SizeX")
        self.assertEqual(item["tangent_type_id"], 1)
        self.assertIsNone(item["keys"][0]["in_handle"])
        self.assertEqual(result["curve_count"], 1)
        self.assertEqual(result["key_count"], 2)


if __name__ == "__main__":
    unittest.main()
