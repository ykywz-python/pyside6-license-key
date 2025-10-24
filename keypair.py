from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519
import re
import os

# 1. Generate a new private key
private_key = ed25519.Ed25519PrivateKey.generate()

# 2. Get the public key
public_key = private_key.public_key()

# 3. Serialize the keys to PEM format (a standard text format)
private_pem = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption()
).decode('utf-8')

public_pem = public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
).decode('utf-8')

print("--- PRIVATE KEY (KEEP THIS SECRET!) ---")
print("Save this in your generator.py and generator.html")
print(private_pem)


# --- Automatically update license_manager.py ---
LICENSE_MANAGER_PATH = os.path.join('src', 'license_manager.py')

try:
    with open(LICENSE_MANAGER_PATH, 'r') as f:
        content = f.read()

    # Use a regular expression to find and replace the PUBLIC_KEY_PEM block
    new_content = re.sub(
        r'(PUBLIC_KEY_PEM = """-----BEGIN PUBLIC KEY-----)(.|\n)*?(-----END PUBLIC KEY-----""")',
        f'PUBLIC_KEY_PEM = """{public_pem.strip()}"""',
        content
    )

    with open(LICENSE_MANAGER_PATH, 'w') as f:
        f.write(new_content)

    print(f"\n✅ Successfully updated public key in {LICENSE_MANAGER_PATH}")
except FileNotFoundError:
    print(f"\n❌ ERROR: Could not find {LICENSE_MANAGER_PATH}. Please update the public key manually:")
    print(public_pem)
