import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]


def run_script(name: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def minimal_png(width: int, height: int) -> bytes:
    return b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + width.to_bytes(4, "big") + height.to_bytes(4, "big")


class InspectAssetsTests(unittest.TestCase):
    def test_orders_numeric_frames_and_reports_dimensions(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            action = root / "idle"
            action.mkdir()
            (action / "idle_10.png").write_bytes(minimal_png(20, 30))
            (action / "idle_2.png").write_bytes(minimal_png(12, 13))
            result = run_script("inspect_pet_assets.py", str(root))
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual([f["file"] for f in report["actions"]["idle"]], ["idle/idle_2.png", "idle/idle_10.png"])
            self.assertEqual(report["actions"]["idle"][0]["width"], 12)

    def test_rejects_directory_without_png_actions(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            result = run_script("inspect_pet_assets.py", raw)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("PNG", result.stderr)


class ValidateProjectTests(unittest.TestCase):
    def test_accepts_minimal_safe_static_pet_site(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "js").mkdir()
            (root / "assets" / "idle").mkdir(parents=True)
            (root / "index.html").write_text('<script src="js/app.js"></script>', encoding="utf-8")
            (root / "js" / "app.js").write_text("const states = ['idle', 'click', 'talk'];", encoding="utf-8")
            (root / "assets" / "idle" / "1.png").write_bytes(minimal_png(8, 8))
            result = run_script("validate_pet_project.py", str(root))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("PASS", result.stdout)

    def test_rejects_embedded_secret(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "index.html").write_text("<main>pet</main>", encoding="utf-8")
            (root / "app.js").write_text("const apiKey = 'sk-1234567890abcdefghijklmnop';", encoding="utf-8")
            result = run_script("validate_pet_project.py", str(root))
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("secret", result.stderr.lower())


if __name__ == "__main__":
    unittest.main()
