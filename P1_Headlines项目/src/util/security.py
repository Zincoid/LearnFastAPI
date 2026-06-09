from passlib.context import CryptContext


crypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def encode_password(password: str):
    return crypt_context.hash(password)

def verify_password(plain_password: str, hashed_password: str):
    return crypt_context.verify(plain_password, hashed_password)
