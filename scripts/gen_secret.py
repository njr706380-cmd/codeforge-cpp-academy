"""Generate instance/secret.key once. Refuses to overwrite an existing key."""
import os
import secrets
from pathlib import Path

instance = Path(__file__).resolve().parent.parent / "instance"
instance.mkdir(exist_ok=True)
key_file = instance / "secret.key"

if key_file.exists():
    print("secret.key already exists, not overwriting.")
else:
    key_file.write_text(secrets.token_hex(32))
    os.chmod(key_file, 0o600)
    print("secret.key created.")
