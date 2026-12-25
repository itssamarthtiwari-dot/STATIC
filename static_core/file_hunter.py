"""Read-only, on-demand text search within explicitly approved folders."""
import os
import re
import stat
from pathlib import Path
from typing import Any

from static_core.storage import add_allowed_folder, get_allowed_folder, list_allowed_folders

ALLOWED_EXTENSIONS = {".txt", ".md", ".csv", ".log"}
BLOCKED_PARTS = {
    ".ssh", ".gnupg", ".aws", ".azure", ".kube", ".config",
    "appdata", "program files", "program files (x86)", "windows",
}
MAX_FILE_BYTES = 512 * 1024
MAX_FILES_PER_SEARCH = 300
MAX_RESULTS = 20


class FolderAccessError(ValueError):
    pass


def _is_hidden(path: Path) -> bool:
    if path.name.startswith("."):
        return True
    try:
        attributes = path.stat(follow_symlinks=False).st_file_attributes
    except (OSError, AttributeError):
        return False
    return bool(attributes & getattr(stat, "FILE_ATTRIBUTE_HIDDEN", 0))


def _safe_path(raw_path: str) -> Path:
    candidate = Path(raw_path).expanduser()
    if candidate.is_symlink():
        raise FolderAccessError("Symbolic-link folders cannot be approved.")
    try:
        resolved = candidate.resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise FolderAccessError("That folder does not exist or cannot be accessed.") from exc
    if os.name == "nt" and str(resolved).startswith("\\\\"):
        raise FolderAccessError("Network shares cannot be approved; choose a local folder.")
    if not resolved.is_dir() or resolved == Path(resolved.anchor):
        raise FolderAccessError("Choose a normal folder, not a drive or filesystem root.")
    parts = {part.casefold() for part in resolved.parts}
    if parts & BLOCKED_PARTS:
        raise FolderAccessError("System and credential-related folders cannot be approved.")
    if _is_hidden(resolved):
        raise FolderAccessError("Hidden folders cannot be approved.")
    return resolved


def approve_folder(raw_path: str, confirmed: bool) -> dict[str, Any]:
    if not confirmed:
        raise FolderAccessError("Explicit confirmation is required to grant folder access.")
    path = _safe_path(raw_path)
    try:
        return add_allowed_folder(str(path))
    except Exception as exc:
        if "UNIQUE constraint" in str(exc):
            raise FolderAccessError("That folder is already approved.") from exc
        raise


def revoke_folder(folder_id: int) -> bool:
    from static_core.storage import remove_allowed_folder
    return remove_allowed_folder(folder_id)


def _is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _blocked_filename(filename: str) -> bool:
    lowered = filename.casefold()
    if lowered.startswith("."):
        return True
    risky_terms = ("credential", "password", "secret", "token", "private_key", "id_rsa")
    return any(term in lowered for term in risky_terms)


def search_approved_folders(query: str, folder_id: int | None = None) -> list[dict[str, str]]:
    query = query.strip()
    if len(query) < 2 or len(query) > 200:
        raise FolderAccessError("Search text must be between 2 and 200 characters.")
    folders = [get_allowed_folder(folder_id)] if folder_id else list_allowed_folders()
    folders = [item for item in folders if item]
    terms = [term.casefold() for term in re.findall(r"[\w-]+", query) if len(term) > 1][:8]
    if not terms:
        return []
    results: list[dict[str, str]] = []
    inspected = 0
    for item in folders:
        stored_root = Path(item["path"])
        if stored_root.is_symlink():
            continue
        try:
            root = stored_root.resolve(strict=True)
        except (OSError, RuntimeError):
            continue
        if not root.is_dir():
            continue
        for current, dirs, filenames in os.walk(root, followlinks=False):
            dirs[:] = [
                name for name in dirs
                if not _is_hidden(Path(current) / name)
                and name.casefold() not in BLOCKED_PARTS
                and not (Path(current) / name).is_symlink()
            ]
            for filename in filenames:
                inspected += 1
                if inspected > MAX_FILES_PER_SEARCH:
                    return results
                path = Path(current) / filename
                if path.is_symlink() or _is_hidden(path) or _blocked_filename(filename):
                    continue
                if path.suffix.casefold() not in ALLOWED_EXTENSIONS:
                    continue
                try:
                    resolved = path.resolve(strict=True)
                    if not _is_within(resolved, root) or not resolved.is_file():
                        continue
                    if resolved.stat().st_size > MAX_FILE_BYTES:
                        continue
                    content = resolved.read_text(encoding="utf-8", errors="ignore")
                except (OSError, UnicodeError, RuntimeError):
                    continue
                lowered = content.casefold()
                if not all(term in lowered for term in terms):
                    continue
                first = min(lowered.find(term) for term in terms if term in lowered)
                start = max(0, first - 180)
                excerpt = content[start:start + 500].replace("\x00", "")
                results.append({"path": str(resolved), "excerpt": excerpt})
                if len(results) >= MAX_RESULTS:
                    return results
    return results
