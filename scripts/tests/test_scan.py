import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location("scan", SCRIPTS / "scan.py")
scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)


class ScanTest(unittest.TestCase):
    def test_linux_wrapper_uses_shell_without_executable_bit(self):
        with patch.object(scan.os, "name", "posix"), patch.object(scan, "tool", return_value="sh"), \
                patch.object(scan.Path, "is_file", return_value=True):
            self.assertEqual("sh", scan.maven()[0])
            self.assertTrue(scan.maven()[1].endswith("mvnw"))


if __name__ == "__main__":
    unittest.main()
