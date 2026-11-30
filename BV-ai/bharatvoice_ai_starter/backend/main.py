from fastapi import FastAPI

app = FastAPI(
    title="BharatVoice AI API",
    description="Communication support API. Not a diagnostic or prescribing system.",
    version="0.1.0",
)

@app.get("/health")
def health():
    return {"status": "ok", "service": "bharatvoice-api"}
