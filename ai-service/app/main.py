from fastapi import FastAPI, Depends
from app.auth import verify_api_key

app = FastAPI(title="LedgerSync AI Service", version="0.1.0")

@app.get("/health", dependencies=[Depends(verify_api_key)])
def health_check():
    return {
        "status": "ok",
        "service": "ledgersync-ai",
        "models": {"matcher": "none", "vendor_risk": "none"}
    }