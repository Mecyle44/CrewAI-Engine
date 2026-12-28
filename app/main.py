import os
import hmac

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="CrewAI Engine",
    description="AI employee orchestration service",
    version="0.3.0"
)


class TaskRequest(BaseModel):
    task: str = Field(min_length=3, max_length=4000)


def verify_api_key(x_api_key):
    app_key = os.getenv("APP_API_KEY")

    if not app_key:
        raise HTTPException(
            status_code=503,
            detail="API authentication is not configured"
        )

    if not x_api_key or not hmac.compare_digest(x_api_key, app_key):
        raise HTTPException(status_code=401, detail="Unauthorized")


@app.get("/")
def home():
    return {
        "status": "online",
        "engine": "CrewAI",
        "version": "0.3.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


# Existing KHALED endpoint preserved
@app.post("/agents/khaled/task")
def khaled_task(
    request: TaskRequest,
    x_api_key: str | None = Header(default=None)
):
    verify_api_key(x_api_key)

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


# New endpoint for the nine specialists
@app.post("/agents/{agent_name}/task")
def specialist_task(
    agent_name: str,
    request: TaskRequest,
    x_api_key: str | None = Header(default=None)
):
    verify_api_key(x_api_key)

    name = agent_name.upper()

    from agents.specialists import SPECIALISTS, create_agent

    if name not in SPECIALISTS:
        raise HTTPException(
            status_code=404,
            detail="Specialist not found"
        )

    try:
        from crewai import Crew, Task, Process

        specialist = create_agent(name)

        job = Task(
            description=request.task,
            expected_output=(
                "A clear, useful and well-structured result "
                "appropriate to the specialist's role."
            ),
            agent=specialist
        )

        crew = Crew(
            agents=[specialist],
            tasks=[job],
            process=Process.sequential,
            verbose=False
        )

        result = crew.kickoff()

        return {
            "agent": name,
            "status": "completed",
            "result": str(result)
        }

    except Exception as exc:
        print(f"{name} task failed: {type(exc).__name__}: {exc}")
        raise HTTPException(
            status_code=502,
            detail=f"{name} could not complete the task. Check service logs."
        ) from exc


@app.post("/team/project")
def team_project(
    request: TaskRequest,
    x_api_key: str | None = Header(default=None)
):
    verify_api_key(x_api_key)

    try:
        from agents.coordinator import run_team_project

        result = run_team_project(request.task)

        return {
            "team": "FortuneCode",
            "status": "completed",
            "result": result
        }

    except Exception as exc:
        print(f"Team project failed: {type(exc).__name__}: {exc}")
        raise HTTPException(
            status_code=502,
            detail="The team project could not be completed. Check service logs."
        ) from exc
