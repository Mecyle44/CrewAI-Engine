import re

from crewai import Crew, Task, Process
from agents.khaled import create_khaled_agent
from agents.specialists import create_agent


SPECIALIST_RULES = {
    "OMAR": [
        "game", "development", "software", "app",
        "android", "mobile", "frontend", "full stack"
    ],
    "ZIAD": [
        "android", "mobile", "cloud", "deployment",
        "hosting", "infrastructure", "server"
    ],
    "ADAM": [
        "backend", "database", "api", "multiplayer",
        "online", "accounts", "server"
    ],
    "NOUR": [
        "design", "ui", "ux", "graphics", "visual",
        "3d", "art", "interface", "realistic"
    ],
    "LAYLA": [
        "product", "game", "app", "project",
        "mobile", "platform"
    ],
    "HANA": [
        "test", "testing", "quality", "bugs",
        "game", "software", "app", "release"
    ],
    "SARA": [
        "operations", "workflow", "schedule",
        "team", "production", "process"
    ],
    "YASMIN": [
        "marketing", "growth", "promotion",
        "audience", "launch", "users"
    ],
    "KARIM": [
        "sales", "customers", "revenue",
        "pricing", "business"
    ],
}


def select_specialists(project: str):
    text = project.lower()
    selected = []

    for name, keywords in SPECIALIST_RULES.items():
        if any(re.search(rf"\b{re.escape(keyword)}\b", text) for keyword in keywords):
            selected.append(name)

    if not selected:
        selected = ["OMAR", "LAYLA"]

    return selected


def run_team_project(project: str):
    selected_names = select_specialists(project)

    khaled = create_khaled_agent()
    specialists = [
        create_agent(name) for name in selected_names
    ]

    planning = Task(
        description=(
            f"Plan this project: {project}. "
            f"The selected specialists are: "
            f"{', '.join(selected_names)}. "
            "Assign clear responsibilities and priorities."
        ),
        expected_output="Short project plan, maximum 150 words.",
        agent=khaled
    )

    specialist_tasks = []

    for name, specialist in zip(selected_names, specialists):
        task = Task(
            description=(
                f"You are {name}. Review the project plan "
                "and provide your most important actions, "
                "recommendations and one major risk. "
                "Stay within your professional role."
            ),
            expected_output="Short specialist report, maximum 100 words.",
            agent=specialist,
            context=[planning]
        )
        specialist_tasks.append(task)

    review = Task(
        description=(
            "Combine the project plan and all specialist reports. "
            "Summarise responsibilities, risks and next steps. "
            "Name the specialists who were selected. "
            "Keep the final report under 300 words."
        ),
        expected_output="Concise FortuneCode project report.",
        agent=khaled,
        context=[planning] + specialist_tasks
    )

    crew = Crew(
        agents=[khaled] + specialists,
        tasks=[planning] + specialist_tasks + [review],
        process=Process.sequential,
        verbose=False
    )

    return str(crew.kickoff())
