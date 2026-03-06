from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=2
)


def hash_password(password: str) -> str:
    return ph.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return ph.verify(password_hash, password)
    except VerifyMismatchError:
        return False
    except Exception:
        return False


def validate_password_policy(password: str):
    if len(password) < 12:
        return False, "Parol kamida 12 belgidan iborat bo‘lishi kerak."

    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(not c.isalnum() for c in password)

    if not has_upper:
        return False, "Parolda kamida 1 ta katta harf bo‘lishi kerak."
    if not has_lower:
        return False, "Parolda kamida 1 ta kichik harf bo‘lishi kerak."
    if not has_digit:
        return False, "Parolda kamida 1 ta raqam bo‘lishi kerak."
    if not has_special:
        return False, "Parolda kamida 1 ta maxsus belgi bo‘lishi kerak."

    common_passwords = {
        "password123!",
        "qwerty123!",
        "123456789Aa!",
        "admin12345Aa!",
        "welcome123Aa!"
    }

    if password in common_passwords:
        return False, "Bu parol juda oddiy. Boshqa parol tanlang."

    return True, "OK"