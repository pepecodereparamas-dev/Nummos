from pydantic import ValidationError
from datetime import date
import hashlib
import secrets
import string

class PwdHasher:
    def __init__(self, pwd: str|None = None):
        
        self.pwd = self.random_pwd() if not pwd else pwd
        self.hashed_pwd = self.hash_pwd(self.pwd)

      
    def verify(self, pwd: str, hashed_pwd: str) -> bool:
        return secrets.compare_digest(self.hash_pwd(pwd), hashed_pwd)


    @staticmethod
    def hash_pwd(pwd: str) -> str:
        return hashlib.sha256(pwd.encode('utf-8')).hexdigest()


    @staticmethod
    def random_pwd() -> str:
        return ''.join(secrets.choice(
            string.ascii_letters + string.digits + string.punctuation
        ) for _ in range(8)
            )


def clear_empty(data: dict) -> dict:
    return {k: (v.strip() if v not in ("", None) else None) for k, v in data.items()}


def validation_error_report(error: ValidationError) -> dict:
    return {
        "number" : error.error_count(),
        "errors" : [{
            k: (v if type(v) != tuple else v[0]) for k, v in e.items() if k in ('loc', 'input')
            } for e in error.errors()]
    }


def create_invoice_number(id: int):
    return "F" + str(date.today().strftime('%y%m%d')) + f"{id:03d}"