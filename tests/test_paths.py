from pathlib import Path

from aipet.paths import resource_path


def test_resource_path_uses_project_root_in_development():
    assert resource_path("actions/idle/idle_0.png") == (
        Path(__file__).parents[1] / "actions/idle/idle_0.png"
    ).resolve()

