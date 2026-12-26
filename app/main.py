from fastapi import FastAPI

app = FastAPI(
    title="CrewAI Engine",
    description="AI employee orchestration service",
    version="0.1.0"
)

@app.get("/")
def home():
    return {
        "status": "online",
        "engine": "CrewAI",
        "version": "0.1.0"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}
