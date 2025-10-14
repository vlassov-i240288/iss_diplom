import hashlib
import binascii
import hmac
import os
from config import HASH_ITERATIONS

# ----------------- Хэширование паролей -----------------
def hash_password(password: str, salt: bytes = None) -> str:
    """
    Возвращает строку "salt_hex:dk_hex"
    """
    if salt is None:
        salt = hashlib.sha256(os.urandom(60)).digest()
    dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, HASH_ITERATIONS)
    return binascii.hexlify(salt).decode() + ":" + binascii.hexlify(dk).decode()

def verify_password(stored_hash: str, password: str) -> bool:
    """
    Проверяет пароль.
    Поддерживается формат: <salt_hex>:<dk_hex>.
    Если в stored_hash нет двоеточия, выполняем простое сравнение (на случай старых записей).
    """
    if not stored_hash:
        return False
    if ":" in stored_hash:
        try:
            salt_hex, dk_hex = stored_hash.split(":")
            salt = binascii.unhexlify(salt_hex.encode())
            dk_stored = binascii.unhexlify(dk_hex.encode())
            dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, HASH_ITERATIONS)
            return hmac.compare_digest(dk, dk_stored)
        except Exception:
            return False
    else:
        # поддержка plain-text на случай старых записей
        return stored_hash == password