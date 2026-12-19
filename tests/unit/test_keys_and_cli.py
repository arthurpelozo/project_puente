"""``puente keys generate`` and the other Phase 0 CLI commands."""

from __future__ import annotations

import base64
import stat
from pathlib import Path

import pytest
from nacl.encoding import Base64Encoder
from nacl.public import PrivateKey, PublicKey, SealedBox

from puente.cli import main
from puente.config import get_settings
from puente.crypto.keys import (
    PRIVATE_KEY_NAME,
    PUBLIC_KEY_NAME,
    KeyLocationError,
    enclosing_git_worktree,
    generate_dev_keypair,
)


def test_generated_keypair_works_and_is_private(tmp_path: Path) -> None:
    keys = generate_dev_keypair(tmp_path / "keys")

    assert stat.S_IMODE(keys.private_path.stat().st_mode) == 0o600
    assert stat.S_IMODE(keys.private_path.parent.stat().st_mode) == 0o700
    private = PrivateKey(keys.private_path.read_bytes().strip(), encoder=Base64Encoder)
    public = PublicKey(keys.public_path.read_bytes().strip(), encoder=Base64Encoder)
    assert private.public_key == public
    assert len(base64.b64decode(keys.public_key_b64)) == 32

    # The point of the pair: the public half seals, only the private half opens.
    sealed = SealedBox(public).encrypt(b"contacto ficticio")
    assert SealedBox(private).decrypt(sealed) == b"contacto ficticio"


def test_refuses_to_write_inside_a_git_working_tree(tmp_path: Path) -> None:
    (tmp_path / "repo" / ".git").mkdir(parents=True)
    with pytest.raises(KeyLocationError, match="git working tree"):
        generate_dev_keypair(tmp_path / "repo" / "secrets" / "keys")
    assert not (tmp_path / "repo" / "secrets").exists()


def test_refuses_this_repository(repo_root: Path) -> None:
    assert enclosing_git_worktree(repo_root / "src") == repo_root
    with pytest.raises(KeyLocationError):
        generate_dev_keypair(repo_root / "keys")
    assert not (repo_root / "keys").exists()


def test_does_not_overwrite_without_force(tmp_path: Path) -> None:
    first = generate_dev_keypair(tmp_path)
    with pytest.raises(FileExistsError, match="--force"):
        generate_dev_keypair(tmp_path)
    second = generate_dev_keypair(tmp_path, force=True)
    assert second.public_key_b64 != first.public_key_b64
    assert stat.S_IMODE((tmp_path / PRIVATE_KEY_NAME).stat().st_mode) == 0o600


def test_cli_prints_env_line_and_never_the_private_key(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["keys", "generate", "--dir", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    public_b64 = (tmp_path / PUBLIC_KEY_NAME).read_text().strip()
    private_b64 = (tmp_path / PRIVATE_KEY_NAME).read_text().strip()
    assert f"PUENTE_VAULT_PUBLIC_KEY={public_b64}" in out
    assert private_b64 not in out


def test_cli_reports_unsafe_location(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / ".git").mkdir()
    assert main(["keys", "generate", "--dir", str(tmp_path / "k")]) == 1
    assert "outside any repository" in capsys.readouterr().err


def test_seed_says_there_is_nothing_to_load(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["seed"]) == 1
    assert "Phase 2" in capsys.readouterr().err


def test_db_commands_explain_a_missing_url(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)  # no .env here
    monkeypatch.delenv("PUENTE_ADMIN_DATABASE_URL", raising=False)
    get_settings.cache_clear()
    try:
        with pytest.raises(SystemExit, match="PUENTE_ADMIN_DATABASE_URL is not set"):
            main(["db", "upgrade"])
    finally:
        get_settings.cache_clear()


def test_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])
    assert exit_info.value.code == 0
    assert capsys.readouterr().out.startswith("puente ")
