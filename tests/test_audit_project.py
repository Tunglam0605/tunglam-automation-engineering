"""Self-test mechanical checks without touching user projects."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location(
    "audit_project", Path(__file__).resolve().parents[1] / "scripts/audit_project.py")
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)


class AuditTests(unittest.TestCase):
    def test_grouping_and_flat_rejection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("core", "bsp"):
                (root / name).mkdir()
                (root / name / "a.cpp").write_text("// sample\n")
            spec = {"profile": "STANDARD", "required_roles": ["logic", "bsp"],
                    "roles": {"logic": ["core"], "bsp": ["bsp"]}}
            self.assertEqual(audit.check_structure(root, spec)["status"], "PASS")
            spec["roles"]["bsp"] = ["core"]
            self.assertEqual(audit.check_structure(root, spec)["status"], "FAIL")

    def test_dependency_negative(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "a.cpp").write_text('#include "domain.h"\n')
            spec = {"forbidden_includes": [{"paths": ["a.cpp"], "patterns": ["domain"]}]}
            self.assertEqual(audit.check_dependencies(root, spec)["status"], "FAIL")
            (root / "a.cpp").write_text('#include "driver.h"\n')
            self.assertEqual(audit.check_dependencies(root, spec)["status"], "PASS")

    def test_no_false_style_pass_without_formatter(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "a.cpp").write_text("int a;\n")
            spec = {"handwritten_sources": ["a.cpp"]}
            self.assertEqual(audit.check_style(root, spec, None)["status"], "NOT RUN")
            (root / "a.cpp").write_text("\tint a;\n")
            self.assertEqual(audit.check_style(root, spec, None)["status"], "FAIL")

    def test_path_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                audit.contained(Path(directory).resolve(), "../outside")

    def test_missing_contract(self):
        self.assertEqual(audit.check_structure(Path.cwd(), {})["status"], "BLOCKED")
        self.assertEqual(audit.check_dependencies(Path.cwd(), {})["status"], "NOT RUN")


if __name__ == "__main__":
    unittest.main()
