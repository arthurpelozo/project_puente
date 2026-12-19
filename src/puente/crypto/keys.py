"""Development vault keypair (``puente keys generate``).

The web server only ever holds the public key: it can seal contact data into
the vault but cannot open it (rule H1, design section 10). The private key belongs
somewhere the server cannot reach. Who holds it in production, and how, is
open decision D3, so this module only creates throwaway keys for local work.

The one thing it enforces strictly: a private key is never written inside a
git working tree, where a careless ``git add .`` would publish it.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from nacl.encoding import Base64Encoder
from nacl.public import PrivateKey

PRIVATE_KEY_NAME = "vault-dev.key"
PUBLIC_KEY_NAME = "vault-dev.pub"


class KeyLocationError(ValueError):
    """The requested key directory is not a safe place for a private key."""


@dataclass(frozen=True)
class GeneratedKeys:
    private_path: Path
    public_path: Path
    public_key_b64: str


def default_key_dir() -> Path:
    config_home = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(config_home) / "puente" / "keys"


def enclosing_git_worktree(path: Path) -> Path | None:
    """Return the nearest ancestor (or ``path`` itself) that holds a ``.git`` entry."""
    for candidate in (path, *path.parents):
        if (candidate / ".git").exists():
            return candidate
    return None


def generate_dev_keypair(directory: Path, *, force: bool = False) -> GeneratedKeys:
    directory = directory.expanduser().resolve()
    worktree = enclosing_git_worktree(directory)
    if worktree is not None:
        raise KeyLocationError(
            f"{directory} is inside the git working tree at {worktree}. "
            "Private keys must live outside any repository."
        )

    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    private_path = directory / PRIVATE_KEY_NAME
    public_path = directory / PUBLIC_KEY_NAME

    if not force and (private_path.exists() or public_path.exists()):
        raise FileExistsError(
            f"{private_path} already exists. Use --force to replace it; "
            "anything sealed with the old public key becomes unreadable."
        )

    key = PrivateKey.generate()
    public_b64 = key.public_key.encode(Base64Encoder).decode("ascii")

    _write_new(private_path, key.encode(Base64Encoder) + b"\n", mode=0o600)
    _write_new(public_path, public_b64.encode("ascii") + b"\n", mode=0o644)
    return GeneratedKeys(private_path, public_path, public_b64)


def _write_new(path: Path, data: bytes, *, mode: int) -> None:
    """Create the file with its final permissions from the first byte.

    Writing first and calling chmod afterwards would leave a window in which
    the private key is readable with the default umask.
    """
    path.unlink(missing_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    with os.fdopen(fd, "wb") as fh:
        fh.write(data)
