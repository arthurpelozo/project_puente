"""Encryption for the vault, attachments and receipt codes.

libsodium sealed boxes (PyNaCl) let the server encrypt with a public key it
holds while the matching private key stays offline. Receipt codes and staff
passwords are hashed with Argon2id. ``vault.py``, ``receipts.py`` and
``files.py`` arrive in Phases 2 and 3; ``keys.py`` exists from Phase 0 so
developers can create a local keypair.
"""
