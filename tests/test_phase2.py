import os
import shutil
from pathlib import Path

from fastapi.testclient import TestClient

from static_core import storage
from static_core.config import Settings, settings
from static_core.file_hunter import FolderAccessError, approve_folder, search_approved_folders
from static_core.main import app

client = TestClient(app)


def test_memory_is_off_by_default_and_requires_opt_in(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "data_dir", str(tmp_path))
    assert storage.memory_enabled() is False
    try:
        storage.save_memory("My favourite editor is VS Code")
        assert False, "Saving should fail while memory is disabled"
    except PermissionError:
        pass


def test_memory_can_be_saved_retrieved_and_deleted(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "data_dir", str(tmp_path))
    storage.set_memory_enabled(True)
    item = storage.save_memory("My current project is STATIC")
    assert item["content"] == "My current project is STATIC"
    assert storage.search_memories("current project") == ["My current project is STATIC"]
    assert storage.update_memory(item["id"], "My current project is still STATIC") is True
    assert storage.list_memories()[0]["content"] == "My current project is still STATIC"
    assert storage.delete_memory(item["id"]) is True
    assert storage.list_memories() == []


def test_disabling_memory_stops_retrieval_without_erasing_notes(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "data_dir", str(tmp_path))
    storage.set_memory_enabled(True)
    storage.save_memory("I prefer concise summaries")
    storage.set_memory_enabled(False)
    assert storage.search_memories("concise summaries") == []
    assert len(storage.list_memories()) == 1


def test_memory_rejects_obvious_credentials(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "data_dir", str(tmp_path))
    storage.set_memory_enabled(True)
    try:
        storage.save_memory("password=hunter2")
        assert False, "Credential-like values must be rejected"
    except ValueError:
        pass


def test_folder_grant_requires_explicit_confirmation(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "data_dir", str(tmp_path / "db"))
    folder = tmp_path / "approved"
    folder.mkdir()
    try:
        approve_folder(str(folder), confirmed=False)
        assert False, "Folder access must require confirmation"
    except FolderAccessError:
        pass


def test_file_hunter_reads_only_supported_non_secret_files(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "data_dir", str(tmp_path / "db"))
    if os.name == "nt":
        folder = Path.home() / "Documents" / "STATIC_TESTS" / tmp_path.name
    else:
        folder = tmp_path / "approved"
    folder.mkdir(parents=True)
    try:
        (folder / "notes.md").write_text(
            "STATIC project uses a local-first architecture.", encoding="utf-8"
        )
        (folder / ".env").write_text(
            "STATIC_SECRET=should never appear", encoding="utf-8"
        )
        (folder / "passwords.txt").write_text(
            "STATIC password should never appear", encoding="utf-8"
        )
        approve_folder(str(folder), confirmed=True)
        results = search_approved_folders("local-first architecture")
        assert len(results) == 1
        assert results[0]["path"].endswith("notes.md")
        assert "local-first" in results[0]["excerpt"]
    finally:
        if os.name == "nt":
            shutil.rmtree(folder, ignore_errors=True)


def test_system_folders_are_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "data_dir", str(tmp_path / "db"))
    blocked = tmp_path / "AppData" / "Roaming"
    blocked.mkdir(parents=True)
    try:
        approve_folder(str(blocked), confirmed=True)
        assert False, "System-related folders must be rejected"
    except FolderAccessError:
        pass


def test_non_loopback_model_endpoint_is_rejected():
    try:
        Settings(ollama_url="https://example.com")
        assert False, "Remote model endpoints must be rejected"
    except ValueError:
        pass


def test_api_memory_requires_enable_and_supports_delete(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "data_dir", str(tmp_path))
    disabled = client.post("/api/memory", json={"content": "A private note"})
    assert disabled.status_code == 403
    enabled = client.post("/api/memory/toggle", json={"enabled": True})
    assert enabled.status_code == 200
    created = client.post("/api/memory", json={"content": "A private note"})
    assert created.status_code == 200
    assert client.get("/api/memory").json()["items"][0]["content"] == "A private note"
    edited = client.put(
        f"/api/memory/{created.json()['id']}",
        json={"content": "An edited private note"},
    )
    assert edited.status_code == 200
    assert client.get("/api/memory").json()["items"][0]["content"] == "An edited private note"
    deleted = client.delete(f"/api/memory/{created.json()['id']}")
    assert deleted.status_code == 200


def test_api_rejects_obvious_credentials(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "data_dir", str(tmp_path))
    storage.set_memory_enabled(True)
    response = client.post("/api/memory", json={"content": "api_key=abc123"})
    assert response.status_code == 400


def test_untrusted_browser_origin_is_rejected():
    response = client.post(
        "/api/memory/toggle",
        json={"enabled": True},
        headers={"Origin": "https://evil.example"},
    )
    assert response.status_code == 403


def test_chat_uses_saved_memory_only_after_opt_in(tmp_path, monkeypatch):
    from static_core import main

    monkeypatch.setattr(settings, "data_dir", str(tmp_path))
    storage.set_memory_enabled(True)
    storage.save_memory("The current project is STATIC")
    captured = {}

    async def fake_generate(message, intent, memory_context=None):
        captured["memory_context"] = memory_context
        return "Local test response"

    monkeypatch.setattr(main, "generate_reply", fake_generate)
    response = client.post("/api/chat", json={"message": "What is my current project?"})
    assert response.status_code == 200
    assert response.json()["memories_used"] == 1
    assert captured["memory_context"] == ["The current project is STATIC"]

    storage.set_memory_enabled(False)
    response = client.post("/api/chat", json={"message": "What is my current project?"})
    assert response.status_code == 200
    assert response.json()["memories_used"] == 0
    assert captured["memory_context"] == []
