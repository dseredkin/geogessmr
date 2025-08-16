import hashlib
import os


class PasswordHasher:
    @staticmethod
    def hash(password: str) -> str:
        salt = os.urandom(16)
        hash_ = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100_000)
        return salt.hex() + ':' + hash_.hex()

    @staticmethod
    def verify(password: str, hashed: str) -> bool:
        salt_hex, hash_hex = hashed.split(':')
        salt = bytes.fromhex(salt_hex)
        hash_ = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100_000)
        return hash_.hex() == hash_hex
