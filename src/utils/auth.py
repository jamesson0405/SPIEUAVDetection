import os
import time
import jwt
from dotenv import load_dotenv

load_dotenv()

def generate_kling_token() -> str:
    access_key = os.getenv("KLING_ACCESS_KEY")
    secret_key = os.getenv("KLING_SECRET_KEY")

    if not access_key or not secret_key:
        raise ValueError("Missing KLING_ACCESS_KEY or KLING_SECRET_KEY in .env")

    now = int(time.time())

    payload = {
        "iss": access_key,
        "exp": now + 1800,
        "nbf": now - 5,
    }

    token = jwt.encode(payload, secret_key, algorithm="HS256")
    return token