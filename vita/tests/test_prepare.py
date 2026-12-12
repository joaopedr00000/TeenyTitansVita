import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prepare import inventory, manifest, VERSION

class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.data = self.root / "TeenyTitans_Data"
        self.managed = self.data / "Managed"
        self.managed.mkdir(parents=True)
        self.write_header(VERSION)
        for name in ("Assembly-CSharp", "UnityEngine", "DOTween"):
            (self.managed / (name + ".dll")).write_bytes(b"MZsynthetic-test-fixture")
    def tearDown(self):
        self.tmp.cleanup()
    def write_header(self, version):
        body = version.encode() + b"\0" + b"\0"*64
        size = 20 + len(body)
        (self.data / "globalgamemanagers").write_bytes(struct.pack(">IIII", len(body), size, 17, size) + b"\0"*4 + body)
    def test_pack_is_deterministic(self):
        report = inventory(self.root)
        self.assertEqual(report, inventory(self.root))
        pack = manifest(report)
        self.assertEqual(pack["game"]["scripting"], "mono")
        self.assertEqual(pack["assemblies"], [{"name":"Assembly-CSharp"}, {"name":"DOTween"}])
        self.assertEqual(len(pack["game"]["builds"][0]["files"]), 4)
    def test_mutation_changes_digest(self):
        before = inventory(self.root)
        (self.managed / "DOTween.dll").write_bytes(b"MZchanged")
        self.assertNotEqual(before["files"], inventory(self.root)["files"])
    def test_wrong_version_rejected(self):
        self.write_header("6000.0.60f1")
        with self.assertRaises(ValueError):
            inventory(self.root)
    def test_missing_assembly_rejected(self):
        (self.managed / "Assembly-CSharp.dll").unlink()
        with self.assertRaises(ValueError):
            inventory(self.root)
    def test_unknown_root_rejected(self):
        with self.assertRaises(ValueError):
            inventory(self.root, ["NotInstalled"])
    def test_bad_pe_rejected(self):
        (self.managed / "DOTween.dll").write_bytes(b"bad")
        with self.assertRaises(ValueError):
            inventory(self.root)
    def test_external_link_rejected(self):
        original = self.managed / "DOTween.dll"
        original.unlink()
        outside = self.root / "outside.dll"
        outside.write_bytes(b"MZsynthetic")
        original.symlink_to(outside)
        with self.assertRaises(ValueError):
            inventory(self.root)
if __name__ == "__main__":
    unittest.main()
