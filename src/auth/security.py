import hashlib
import hmac
import secrets
import string
import re


def is_valid_password(pwd: str) -> bool:
    return bool(re.match(
        r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^a-zA-Z0-9]).{8,}$', 
        pwd
        ))


def hash_pwd(pwd: str) -> str:
    salt = secrets.token_hex(16)
    hashed = hashlib.sha256((salt + pwd).encode('utf-8')).hexdigest()
    return f"{salt}${hashed}"


def verify(pwd: str, stored: str) -> bool:
    salt, hashed = stored.split("$", 1)
    check = hashlib.sha256((salt + pwd).encode('utf-8')).hexdigest()
    return hmac.compare_digest(check, hashed)


def random_pwd() -> str:
    uppercase = string.ascii_uppercase
    lowercase = string.ascii_lowercase
    numbers = string.digits
    special = string.punctuation

    password = [
        secrets.choice(uppercase),
        secrets.choice(lowercase),
        secrets.choice(numbers),
        secrets.choice(special),
    ]

    all_chars = uppercase + lowercase + numbers + special

    password += [
        secrets.choice(all_chars)
        for _ in range(4)
    ]

    secrets.SystemRandom().shuffle(password)

    return ''.join(password)