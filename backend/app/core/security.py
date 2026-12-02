from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_crypt_context() -> CryptContext:
    return pwd_context
