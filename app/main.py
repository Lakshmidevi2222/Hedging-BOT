from fastapi import FastAPI

app = FastAPI(title="Hedging Bot API")

@app.get("/health")
async def health():
    return {"status": "ok"}
