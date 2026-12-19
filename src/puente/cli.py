"""Command line interface: ``puente db|keys|seed``.

argparse rather than a CLI framework: a handful of subcommands does not
justify another dependency. ``report`` and ``export`` arrive with their code
in Phase 5. ``seed`` is part of the documented
setup from the start, so it exists now and says plainly that there is
nothing to load yet.
"""

from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from puente import __version__
from puente.config import get_settings

Handler = Callable[[argparse.Namespace], int]


def _admin_url() -> str:
    url = get_settings().admin_database_url
    if url is None:
        raise SystemExit(
            "PUENTE_ADMIN_DATABASE_URL is not set. Copy deploy/.env.example to "
            "deploy/.env or export the variable (see README, Run it)."
        )
    return url.get_secret_value()


def cmd_db_upgrade(args: argparse.Namespace) -> int:
    from puente.db import migrate

    migrate.upgrade(_admin_url(), args.revision)
    return 0


def cmd_db_downgrade(args: argparse.Namespace) -> int:
    from puente.db import migrate

    migrate.downgrade(_admin_url(), args.revision)
    return 0


def cmd_db_current(args: argparse.Namespace) -> int:
    from puente.db import migrate

    migrate.current(_admin_url())
    return 0


def cmd_keys_generate(args: argparse.Namespace) -> int:
    from puente.crypto.keys import KeyLocationError, default_key_dir, generate_dev_keypair

    directory: Path = args.dir or get_settings().key_dir or default_key_dir()
    try:
        keys = generate_dev_keypair(directory, force=args.force)
    except (KeyLocationError, FileExistsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"private key: {keys.private_path} (mode 0600, keep it off the server)")
    print(f"public key:  {keys.public_path}")
    print()
    print("Add this line to deploy/.env so the app can seal contact data:")
    print(f"PUENTE_VAULT_PUBLIC_KEY={keys.public_key_b64}")
    print()
    print("Development use only. Production key custody is open decision D3.")
    return 0


def cmd_seed(args: argparse.Namespace) -> int:
    print(
        "Nothing to seed yet. The synthetic cases (design section 9.1) and the tables "
        "they load into arrive in Phase 2.",
        file=sys.stderr,
    )
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="puente", description="Puente command line tools.")
    parser.add_argument("--version", action="version", version=f"puente {__version__}")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    db = commands.add_parser("db", help="database migrations (needs PUENTE_ADMIN_DATABASE_URL)")
    db_commands = db.add_subparsers(dest="db_command", required=True, metavar="ACTION")
    up = db_commands.add_parser("upgrade", help="apply migrations")
    up.add_argument("revision", nargs="?", default="head")
    up.set_defaults(handler=cmd_db_upgrade)
    down = db_commands.add_parser("downgrade", help="revert migrations")
    down.add_argument("revision", help='target revision, e.g. "-1" or "base"')
    down.set_defaults(handler=cmd_db_downgrade)
    cur = db_commands.add_parser("current", help="show the applied revision")
    cur.set_defaults(handler=cmd_db_current)

    keys = commands.add_parser("keys", help="vault keys")
    keys_commands = keys.add_subparsers(dest="keys_command", required=True, metavar="ACTION")
    gen = keys_commands.add_parser("generate", help="create a development vault keypair")
    gen.add_argument("--dir", type=Path, help="output directory (default: ~/.config/puente/keys)")
    gen.add_argument("--force", action="store_true", help="replace an existing keypair")
    gen.set_defaults(handler=cmd_keys_generate)

    seed = commands.add_parser("seed", help="load synthetic cases (Phase 2)")
    seed.set_defaults(handler=cmd_seed)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    # Alembic reports each applied revision through logging.
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    handler: Handler = args.handler
    return handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
