import sys
import tempfile
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit import scan

class AuditTests(unittest.TestCase):
    def test_physics_and_shader(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p/"game.cs").write_text("Physics.Raycast(a); Physics2D.OverlapPoint(b);\n// Physics.Fake();\n[DllImport(\"native\")]")
            (p/"game.shader").write_text('Shader "Example/Test" { SubShader { Pass { } } }')
            d = scan(p)
            self.assertEqual(d["calls"]["physics3d"], {"Raycast":1})
            self.assertEqual(d["calls"]["physics2d"], {"OverlapPoint":1})
            self.assertEqual(d["calls"]["native_import"], {"native":1})
            self.assertEqual(d["shaders"][0]["name"], "Example/Test")
    def test_empty_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                scan(tmp)
