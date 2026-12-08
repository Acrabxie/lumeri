"""The names the rename kept move in two releases; this one reads both spellings and writes the old.

See ``lumeri/legacy_names.py``.
"""
from __future__ import annotations

import importlib
import runpy
import sys
from pathlib import Path

import pytest

from lumeri import home, legacy_names

OLD = "gem" + "ia"
OLD_SCRIPT = "lumer" + "ai"
REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def user_home(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    # Path.home() reads USERPROFILE on Windows and ignores HOME there.
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    return tmp_path


def test_this_release_writes_the_old_spellings_and_reads_both():
    assert legacy_names.WRITES_NEW_NAMES is False
    assert legacy_names.written("lumeri.project") == f"{OLD}.project"
    assert legacy_names.written("Lumeri Session") == f"{OLD.capitalize()} Session"
    assert legacy_names.written("lumeri_script") == f"{OLD_SCRIPT}_script"
    assert legacy_names.current(f"{OLD}.project") == "lumeri.project"
    assert legacy_names.current("lumeri.project") == "lumeri.project"
    assert legacy_names.current("anything else") == "anything else"
    assert legacy_names.current_prefixed(f"{OLD}://media/a/b", "lumeri", "://") == "lumeri://media/a/b"
    assert legacy_names.current_prefixed("lumeri:usd_stage:s:1", "lumeri", ":") == "lumeri:usd_stage:s:1"
    with pytest.raises(KeyError):
        legacy_names.written("not.kept")


def test_a_new_entry_still_goes_in_the_old_home(user_home):
    assert home.data_path(home.CONFIG_FILE) == user_home / f".{OLD}" / "config.json"
    assert home.data_path("memory", "daily", "x.md") == user_home / f".{OLD}" / "memory" / "daily" / "x.md"


def test_an_entry_already_in_the_new_home_is_read_there(user_home):
    (user_home / ".lumeri" / "memory").mkdir(parents=True)
    (user_home / f".{OLD}" / "memory").mkdir(parents=True)
    (user_home / f".{OLD}" / "skills").mkdir(parents=True)
    # The first part decides, so a folder is never split between the homes.
    assert home.data_path("memory", "daily", "x.md") == user_home / ".lumeri" / "memory" / "daily" / "x.md"
    assert home.data_path("skills") == user_home / f".{OLD}" / "skills"
    assert home.data_path(home.CONFIG_FILE) == user_home / f".{OLD}" / "config.json"
    assert home.data_paths(home.CONFIG_FILE) == (user_home / ".lumeri" / "engine-config.json",
                                                 user_home / f".{OLD}" / "config.json")


def test_the_engine_config_is_never_the_public_config_json(user_home):
    # ~/.lumeri/config.json is the desktop app's and the CLI's older public config.
    (user_home / ".lumeri").mkdir()
    (user_home / ".lumeri" / "config.json").write_text('{"runtime": {}}', encoding="utf-8")
    (user_home / f".{OLD}").mkdir()
    (user_home / f".{OLD}" / "config.json").write_text('{"openrouter_api_key": "k"}', encoding="utf-8")
    assert home.data_path(home.CONFIG_FILE) == user_home / f".{OLD}" / "config.json"
    (user_home / ".lumeri" / "engine-config.json").write_text("{}", encoding="utf-8")
    assert home.data_path(home.CONFIG_FILE) == user_home / ".lumeri" / "engine-config.json"


def test_the_shell_sandbox_denies_the_config_in_both_homes(user_home):
    import lumeri.sandbox_v4 as sandbox_v4

    reloaded = importlib.reload(sandbox_v4)
    assert str(user_home / ".lumeri" / "engine-config.json") in reloaded.DEFAULT_CREDENTIAL_DENY
    assert str(user_home / f".{OLD}" / "config.json") in reloaded.DEFAULT_CREDENTIAL_DENY


def test_projects_in_either_schema_are_canonical():
    from lumeri.project_model import PROJECT_SCHEMA, empty_project, is_canonical_project

    project = empty_project()
    assert project["schema"] == PROJECT_SCHEMA == f"{OLD}.project"
    assert project["metadata"]["generator"] == OLD
    assert is_canonical_project(project)
    assert is_canonical_project({**project, "schema": "lumeri.project"})
    assert not is_canonical_project({**project, "schema": "other.project"})


def test_entity_references_are_written_old_and_read_in_either_scheme():
    from lumeri.asset_identity import (
        asset_identity_for_record,
        build_entity_reference,
        parse_entity_reference,
    )

    ref = build_entity_reference(asset_id="a1", account_id="local", fingerprint="f" * 16)
    assert ref.startswith(f"{OLD}://media/")
    new_ref = "lumeri://" + ref.split("://", 1)[1]
    for value in (ref, new_ref):
        parsed = parse_entity_reference(value)
        assert (parsed.account_id, parsed.asset_id) == ("local", "a1")
    with pytest.raises(ValueError):
        parse_entity_reference("other://" + ref.split("://", 1)[1])
    identity = asset_identity_for_record({"asset_id": "a1", "fingerprint": "f" * 16})
    assert identity["traits"]["versioned_asset"]["source"] == f"{OLD}_media_library"


def test_otio_package_metadata_is_read_under_either_key():
    pytest.importorskip("cv2")
    from lumeri.video import opentimelineio_package as otio

    for key in (f"{OLD}_package", "lumeri_package"):
        assert otio._from_otio_json({"metadata": {key: {"id": "p"}}})["package"] == {"id": "p"}
    assert otio._from_otio_json({"metadata": {}})["package"] == {}


def test_usd_and_openxr_identifiers_keep_the_old_prefix():
    from lumeri.openxr_spatial_delivery import build_openxr_spatial_delivery_profile
    from lumeri.usd_stage_identity import build_openusd_stage_identity

    stage = build_openusd_stage_identity({"stage": {}, "usd_layers": [{"layer_id": "l1", "asset_ref": "a"}]})
    assert stage["stage"]["stage_identifier"].startswith(f"{OLD}:usd_stage:{OLD}_stage:")
    profile = build_openxr_spatial_delivery_profile([{"effect": "e", "sources": [{"asset_ref": "a"}]}])
    assert profile["profile"]["profile_identifier"].startswith(f"{OLD}:openxr:{OLD}_openxr_spatial_delivery:")
    assert profile["action_sets"][0]["set_id"] == f"{OLD}_spatial_review"


def test_python_dash_m_with_the_old_name_runs_lumeri(monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(runpy, "run_module", lambda name, **kwargs: calls.append((name, kwargs)))
    monkeypatch.delitem(sys.modules, f"{OLD}.__main__", raising=False)
    importlib.import_module(f"{OLD}.__main__")
    assert calls == [("lumeri", {"run_name": "__main__", "alter_sys": True})]
    assert "python -m lumeri" in capsys.readouterr().err


def test_every_kept_name_has_one_new_spelling():
    table = legacy_names.KEPT_NAMES
    assert len(set(table.values())) == len(table)
    assert all(OLD in old.lower() or OLD_SCRIPT in old.lower() for old in table)
    assert not any(OLD in new.lower() or OLD_SCRIPT in new.lower() for new in table.values())


def test_an_untitled_session_in_either_spelling_takes_its_first_message():
    from lumeri.session_history import UNTITLED_SESSION, _session_title

    assert f"{OLD.capitalize()} Session" == UNTITLED_SESSION
    messages = [{"role": "user", "content": "cut the trailer"}]
    for title in (f"{OLD.capitalize()} Session", "Lumeri Session"):
        assert _session_title({"title": title, "messages": messages}) == "cut the trailer"
    assert _session_title({"title": "Trailer", "messages": messages}) == "Trailer"


def test_the_frontend_treats_either_untitled_title_as_untitled():
    text = (REPO / "static/v3/v3.js").read_text(encoding="utf-8")
    assert f'const UNTITLED_SESSION_TITLES = ["{OLD.capitalize()} Session", "Lumeri Session"];' in text
    assert f'!== "{OLD.capitalize()} Session"' not in text


def test_library_files_follow_the_library_into_the_new_home(user_home, monkeypatch):
    # Records store absolute paths; once the library folder moves to the new
    # home, those paths must point at the moved files, not the old home.
    from lumeri import media_library

    monkeypatch.setattr(media_library, "LOCAL_MEDIA_ROOT", home.data_path("media"))
    assert user_home / f".{OLD}" / "media" == media_library.LOCAL_MEDIA_ROOT
    source = user_home / "clip.mp4"
    source.write_bytes(b"not really a video")
    asset = media_library.import_media("local", source)
    asset_id = asset["asset_id"]

    (user_home / ".lumeri").mkdir()
    (user_home / f".{OLD}" / "media").rename(user_home / ".lumeri" / "media")
    monkeypatch.setattr(media_library, "LOCAL_MEDIA_ROOT", home.data_path("media"))
    assert user_home / ".lumeri" / "media" == media_library.LOCAL_MEDIA_ROOT

    moved = media_library.get_asset("local", asset_id)
    original = media_library.resolve_asset_file("local", asset_id, "original")
    assert original.is_file()
    assert original.parent == user_home / ".lumeri" / "media" / "originals"
    for key in ("original_path", "storage_path", "source_path"):
        assert Path(moved[key]) == original
    assert Path(media_library.default_clip_for_asset(moved)["serverPath"]) == original


def test_setup_saves_go_to_the_engine_config_wherever_it_is_now(user_home, monkeypatch):
    # A server started before ~/.lumeri/engine-config.json existed must not keep
    # writing the old file once the new one is there.
    import json
    import threading
    import urllib.request
    from http.server import ThreadingHTTPServer

    import server

    for name in ("LUMERI_V3_MODEL", "GEMINI_API_KEY", "VERTEX_PROJECT"):
        monkeypatch.delenv(name, raising=False)
    old = user_home / f".{OLD}" / "config.json"
    new = user_home / ".lumeri" / "engine-config.json"
    old.parent.mkdir()
    old.write_text('{"lumeri_v3_model": "old"}', encoding="utf-8")
    # What a module-level path resolved at import would hold.
    monkeypatch.setattr(server, "_CONFIG_PATH", old, raising=False)
    new.parent.mkdir()
    new.write_text('{"lumeri_v3_model": "new", "vertex_project": "p"}', encoding="utf-8")

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server._Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        request = urllib.request.Request(
            f"http://127.0.0.1:{httpd.server_address[1]}/config",
            data=json.dumps({"model": "saved"}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=10) as response:
            assert json.loads(response.read())["saved"] is True
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert json.loads(new.read_text(encoding="utf-8")) == {"lumeri_v3_model": "saved", "vertex_project": "p"}
    assert json.loads(old.read_text(encoding="utf-8")) == {"lumeri_v3_model": "old"}


def test_the_shell_sandbox_cannot_plant_its_own_off_switch(user_home, tmp_path):
    # The sandbox may create new files under home, and the sandbox setting in
    # the new home wins over the old one, so a sandboxed command must not be
    # able to create it, or the home folder it lives in, in either home.
    import lumeri.sandbox_v4 as sandbox_v4

    reloaded = importlib.reload(sandbox_v4)
    profile = reloaded.build_two_tier_profile(tmp_path / "ws", credential_deny=[])

    def literal(path):
        return f'(literal "{reloaded._escape_profile_path(path.resolve())}")'

    for path in (
        user_home / ".lumeri" / "sandbox_state.json",
        user_home / f".{OLD}" / "sandbox_state.json",
    ):
        assert f"(deny file-write-create {literal(path)})" in profile
        assert f"(deny file-write* {literal(path)})" in profile
    for folder in (user_home / ".lumeri", user_home / f".{OLD}"):
        assert f"(deny file-write-create {literal(folder)})" in profile
    # The workspace rule still comes last, so the workspace stays fully writable.
    assert profile.index("sandbox_state.json") < profile.index("write tier 1")
