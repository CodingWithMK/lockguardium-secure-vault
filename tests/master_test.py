from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

master = "Correct horse battery staple"
salt = b"\x00" * 16 # Deterministic for testing
iters = 200_000
length = 32

salt2 = b"\x01" * 16

kdf = PBKDF2HMAC(
    algorithm=hashes.SHA256(),
    length=length,
    salt=salt,
    iterations=iters
)
root_key = kdf.derive(master.encode())

kdf2 = PBKDF2HMAC(
    algorithm=hashes.SHA256(),
    length=length,
    salt=salt,
    iterations=iters
)
root_key2 = kdf2.derive(master.encode())

kdf3 = PBKDF2HMAC(
    algorithm=hashes.SHA256(),
    length=length,
    salt=salt,
    iterations=iters
)
root_key3 = kdf3.derive("Wrong master".encode())

kdf4 = PBKDF2HMAC(
    algorithm=hashes.SHA256(),
    length=length,
    salt=salt2,
    iterations=iters
)
root_key4 = kdf4.derive(master.encode())

assert isinstance(root_key, bytes)
assert len(root_key) == length

assert root_key2 == root_key

assert root_key3 != root_key

assert root_key4 != root_key

print("PBKDF2 -> bytes OK, len:", len(root_key))

print("Deterministic OK")

print("Different master -> different key OK")

print("Different salt -> different key OK")