#!/usr/bin/env python3
"""Standard-library tests for the compact RAMSES mesh reader."""
import importlib.util
import struct
import unittest
from pathlib import Path
TOOL=Path(__file__).resolve().parents[1]/"tools"/"decode_ramses_27_compact_meshes.py"
SPEC=importlib.util.spec_from_file_location("compact_mesh_reader",TOOL)
reader=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader)

class CompactMeshReaderTests(unittest.TestCase):
    def test_sidecar_id_to_toc_hash(self):
        value="0x00112233445566778899aabbccddeeff"
        self.assertEqual(reader.sidecar_to_toc_hash(value),"7766554433221100ffeeddccbbaa9988")

    def test_descriptor_index_records(self):
        payload=bytearray(struct.pack("<I",2))
        payload.extend(struct.pack("<I",1))
        payload.extend(bytes.fromhex("00112233445566778899aabbccddeeff"))
        payload.extend(struct.pack("<IIII",12,0,256,44))
        payload.extend(struct.pack("<I",6))
        payload.extend(bytes.fromhex("ffeeddccbbaa99887766554433221100"))
        payload.extend(struct.pack("<IIII",100,40,300,100))
        payload.extend(bytes(500-len(payload)))
        records=reader.parse_descriptors(bytes(payload),0)
        self.assertEqual(records[0]["kind"],1)
        self.assertEqual(records[0]["header_size"],32)
        self.assertEqual(records[1]["kind"],6)
        self.assertEqual(records[1]["header_size"],60)

    def test_attribute_descriptor_hash_offsets(self):
        ordinary=bytearray(80)
        ordinary[24:40]=bytes.fromhex("00112233445566778899aabbccddeeff")
        self.assertEqual(reader.attribute_descriptor_hash(bytes(ordinary),0),
                         "00112233445566778899aabbccddeeff")
        invalid=bytearray(80)
        invalid[16:37]=b"GFXIDENTIFIER_INVALID"
        invalid[45:61]=bytes.fromhex("ffeeddccbbaa99887766554433221100")
        self.assertEqual(reader.attribute_descriptor_hash(bytes(invalid),0),
                         "ffeeddccbbaa99887766554433221100")

    def test_uncompressed_descriptor_payload(self):
        raw=b"0123456789abcdef"
        resource=b"H"*16+raw
        item={"descriptor_index":0,"raw_size":len(raw),"compressed_size":0,
              "payload_offset":0,"header_size":16}
        self.assertEqual(reader.decode_descriptor(resource,item),raw)

    def test_shader_pair_split(self):
        raw=(b"#version 100\nvoid main(){ gl_Position=vec4(0.0); }\0"
             b"#version 100\nvoid main(){ gl_FragColor=vec4(1.0); }\0")
        vertex,fragment=reader.split_shader(raw)
        self.assertIn("gl_Position",vertex)
        self.assertIn("gl_FragColor",fragment)

    def test_expected_attribute_byte_sizes(self):
        self.assertEqual(reader.expected_attribute_size({"type":"Vector3fArray","count":"4"}),48)
        self.assertEqual(reader.expected_attribute_size({"type":"UInt16Array","count":"2"}),12)

if __name__=="__main__":
    unittest.main()
