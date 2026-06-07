from fastapi import FastAPI
from backend.app.routes import health, upload, forecast, security

app = FastAPI(
    title="YellowSense Maritime Intelligence API",
    version="0.1.0"
)

app.include_router(health.router)
app.include_router(upload.router)
app.include_router(forecast.router)
app.include_router(security.router)

@app.get("/")
def root():
    return {"message": "YellowSense Maritime Backend is running"}
