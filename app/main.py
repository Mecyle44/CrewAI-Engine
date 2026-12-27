import os
import hmac

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="CrewAI Engine",
    description="AI employee orchestration service",
    version="0.2.0"
)


class TaskRequest(BaseModel):
    task: str = Field(min_length=3, max_length=4000)


@app.get("/")
def home():
    return {
        "status": "online",
        "engine": "CrewAI",
        "version": "0.2.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/agents/khaled/task")
def khaled_task(
    request: TaskRequest,
    x_api_key: str | None = Header(default=None)
):
    app_key = os.getenv("APP_API_KEY")

    if not app_key:
        raise HTTPException(
            status_code=503,
            detail="API authentication is not configured"
        )

    if not x_api_key or not hmac.compare_digest(x_api_key, app_key):
        raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        from crewai import Crew, Task, Process
        from agents.khaled import create_khaled_agent

        khaled = create_khaled_agent()

        job = Task(
            description=request.task,
            expected_output=(
                "A clear, useful and well-structured answer "
                "that addresses the requested task."
            ),
            agent=khaled
        )

        crew = Crew(
            agents=[khaled],
            tasks=[job],
            process=Process.sequential,
            verbose=False
        )

        result = crew.kickoff()

        return {
            "agent": "KHALED",
            "status": "completed",
            "result": str(result)
        }

    except Exception as exc:
        print(f"KHALED task failed: {type(exc).__name__}: {exc}")
        raise HTTPException(
            status_code=502,
            detail="KHALED could not complete the task. Check service logs."
        ) from exc
