import os
from fastapi import Header, HTTPException
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("INTERNAL_API_KEY", "ledgersync-dev-secret-123")

def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid internal API key")