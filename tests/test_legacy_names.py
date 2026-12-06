"""The old engine and script names still work where saved data or settings use them."""
from __future__ import annotations

import pytest

from lumeri import legacy_names
from lumeri.asset_identity import build_entity_reference, parse_entity_reference
from lumeri.legacy_names import (
    apply_legacy_env,
    current_import_name,
    current_registry_id,
    current_uri,
)

OLD_ENGINE = "gem" + "ia"
OLD_SCRIPT = "lumer" + "ai"


def test_old_env_names_fill_current_names():
    env = {
        f"{OLD_ENGINE.upper()}_HOST": "0.0.0.0",
        f"{OLD_SCRIPT.upper()}_PROJECT_ROOT": "/tmp/p",
        "LUMERI_PORT": "9000",
        f"{OLD_ENGINE.upper()}_PORT": "7788",
        "LUMERI_STABILITY_GATE": "",
        f"{OLD_ENGINE.upper()}_STABILITY_GATE": "no",
    }
    filled = apply_legacy_env(env)
    assert env["LUMERI_HOST"] == "0.0.0.0"
    assert env["LUMERI_PROJECT_ROOT"] == "/tmp/p"
    assert env["LUMERI_PORT"] == "9000"  # a current value always wins
    assert env["LUMERI_STABILITY_GATE"] == "no"  # empty counts as unset
    assert sorted(filled) == ["LUMERI_HOST", "LUMERI_PROJECT_ROOT", "LUMERI_STABILITY_GATE"]


def test_bare_prefix_is_ignored():
    env = {f"{OLD_ENGINE.upper()}_": "x"}
    assert apply_legacy_env(env) == []
    assert "LUMERI_" not in env


def test_old_import_root_maps_to_script_runtime():
    assert current_import_name(OLD_SCRIPT) == "lumeri_script"
    assert current_import_name(f"{OLD_SCRIPT}.patches") == "lumeri_script.patches"
    assert current_import_name("json") == "json"


def test_sandbox_accepts_scripts_that_use_the_old_import():
    pytest.importorskip("cv2")
    from lumeri_script import sandbox

    sandbox.validate_script(f"import {OLD_SCRIPT} as lm\n")
    sandbox.validate_script("import lumeri_script as lm\n")
    with pytest.raises(sandbox.SandboxViolation):
        sandbox.validate_script("import os\n")


def test_old_uri_scheme_maps_to_current():
    assert current_uri(f"{OLD_ENGINE}://session/s1/timeline") == "lumeri://session/s1/timeline"
    assert current_uri(f"{OLD_ENGINE.upper()}://session/a") == "lumeri://session/a"
    assert current_uri("https://example.com") == "https://example.com"
    assert current_uri("no-scheme") == "no-scheme"


def test_new_entity_references_use_the_current_scheme_and_saved_ones_still_parse():
    ref = build_entity_reference(asset_id="a1", account_id="local", fingerprint="f" * 16)
    assert ref.startswith("lumeri://media/")
    saved = f"{OLD_ENGINE}://" + ref.split("://", 1)[1]
    for value in (ref, saved):
        parsed = parse_entity_reference(value)
        assert (parsed.account_id, parsed.asset_id, parsed.fingerprint) == ("local", "a1", "f" * 16)


def test_old_registry_ids_resolve():
    pytest.importorskip("cv2")
    from lumeri.registry import get_info, resolve

    old = f"{OLD_ENGINE}.picture.color.color_grade"
    assert current_registry_id(old) == "lumeri.picture.color.color_grade"
    assert resolve(old) is resolve("lumeri.picture.color.color_grade")
    assert get_info(old).func is get_info("lumeri.picture.color.color_grade").func


def test_module_lists_only_old_names_it_maps():
    assert legacy_names.LEGACY_IMPORT_NAMES == {OLD_SCRIPT: "lumeri_script"}
    assert legacy_names.LEGACY_URI_SCHEMES == {OLD_ENGINE: "lumeri"}


def test_sandbox_child_preserves_patches_for_legacy_dotted_imports(tmp_path):
    pytest.importorskip("cv2")
    from lumeri_script import sandbox

    media_file = tmp_path / "clip.mp4"
    media_file.write_bytes(b"fake")
    project_state = {
        "assets": [
            {
                "id": "asset_1",
                "asset_id": "asset_1",
                "name": "clip.mp4",
                "media_kind": "video",
                "source_path": str(media_file),
                "duration": 2.0,
            }
        ],
        "timeline": {"tracks": [{"id": "V1", "kind": "video", "clips": []}]},
    }

    for script in (
        f"from {OLD_SCRIPT}.runtime import timeline_insert\n"
        f"timeline_insert({{'asset_id': 'asset_1', 'path': {str(media_file)!r}, 'duration': 2.0}})\n",
        f"import {OLD_SCRIPT}.runtime as rt\n"
        f"rt.timeline_insert({{'asset_id': 'asset_1', 'path': {str(media_file)!r}, 'duration': 2.0}})\n",
        f"import {OLD_SCRIPT} as lm\n"
        f"lm.timeline_insert({{'asset_id': 'asset_1', 'path': {str(media_file)!r}, 'duration': 2.0}})\n",
    ):
        result = sandbox.execute_script(
            script,
            project_root=tmp_path,
            output_dir=tmp_path / "out",
            project_state=project_state,
            session_id="sess_legacy_dotted",
        )
        assert result.ok, result.stderr
        assert len(result.patches) == 1, f"expected patch for script:\n{script}\nstderr={result.stderr}"
        assert result.patches[0]["ops"][0]["op"] == "insert_clip"
