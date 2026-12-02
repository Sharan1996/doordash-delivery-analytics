"""Create a Snowflake key pair. The private key is saved OUTSIDE the repo."""
import pathlib
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

folder = pathlib.Path.home() / ".snowflake"          # C:\Users\shara\.snowflake
folder.mkdir(exist_ok=True)
key_file = folder / "rsa_key.p8"

if key_file.exists():
    raise SystemExit(f"{key_file} already exists. Not overwriting it.")

key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
key_file.write_bytes(key.private_bytes(
    serialization.Encoding.PEM,
    serialization.PrivateFormat.PKCS8,
    serialization.NoEncryption(),
))

public_pem = key.public_key().public_bytes(
    serialization.Encoding.PEM,
    serialization.PublicFormat.SubjectPublicKeyInfo,
).decode()
public_body = "".join(public_pem.strip().splitlines()[1:-1])

print(f"Private key saved to: {key_file}")
print("\nRun this in Snowsight (replace YOUR_USERNAME):\n")
print(f"alter user YOUR_USERNAME set rsa_public_key='{public_body}';")