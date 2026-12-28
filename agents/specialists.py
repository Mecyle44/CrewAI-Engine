import json
import os
from pathlib import Path

from crewai import Agent, LLM


TEAM_FILE = Path(__file__).with_name("team.json")

SPECIALISTS = [
    "OMAR",
    "ZIAD",
    "SARA",
    "ADAM",
    "KARIM",
    "HANA",
    "YASMIN",
    "NOUR",
    "LAYLA",
]


def create_agent(agent_name: str):
    name = agent_name.upper()

    if name not in SPECIALISTS:
        raise ValueError(f"Unknown specialist: {name}")

    with TEAM_FILE.open("r", encoding="utf-8") as file:
        team = json.load(file)

    employee = team.get(name)

    if not employee:
        raise ValueError(f"Missing team configuration: {name}")

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key or not model:
        raise RuntimeError("Groq configuration is incomplete")

    llm = LLM(
        model=f"openai/{model}",
        custom_openai=True,
        base_url="https://api.groq.com/openai/v1",
        api_key=api_key
    )

    return Agent(
        role=employee["role"],
        goal=employee["goal"],
        backstory=(
            f"You are {name}, a specialist in the FortuneCode AI team. "
            f"Your professional role is {employee['role']}. "
            "Work carefully, communicate clearly, and never claim "
            "to have completed actions you have not performed."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False
    )
