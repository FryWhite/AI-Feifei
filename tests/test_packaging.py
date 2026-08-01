from pathlib import Path


def test_packaging_bundles_actions_without_secrets():
    root = Path(__file__).parents[1]
    spec = (root / "packaging/aipet.spec").read_text(encoding="utf-8")
    assert '"actions"' in spec
    assert "console=False" in spec
    assert "api_key" not in spec.lower()
    assert not (root / "config.ini").exists()

