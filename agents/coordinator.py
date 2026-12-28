from crewai import Crew, Task, Process
from agents.khaled import create_khaled_agent
from agents.specialists import create_agent


def run_team_project(project: str):
    khaled = create_khaled_agent()
    omar = create_agent("OMAR")
    ziad = create_agent("ZIAD")

    planning = Task(
        description=(
            f"Plan this project: {project}. "
            "Assign development and infrastructure responsibilities."
        ),
        expected_output="Short project plan, maximum 200 words.",
        agent=khaled
    )

    development = Task(
        description=(
            "Review the project plan. Give the three most important "
            "development actions and one major technical risk."
        ),
        expected_output="Short development report, maximum 120 words.",
        agent=omar,
        context=[planning]
    )

    infrastructure = Task(
        description=(
            "Review the project plan. Give the three most important "
            "infrastructure actions and one major deployment risk."
        ),
        expected_output="Short DevOps report, maximum 120 words.",
        agent=ziad,
        context=[planning]
    )

    review = Task(
        description=(
            "Combine the project plan and specialist reports. "
            "Summarise responsibilities, risks and next steps. "
            "Keep the final report under 300 words."
        ),
        expected_output="Concise FortuneCode project report.",
        agent=khaled,
        context=[planning, development, infrastructure]
    )

    crew = Crew(
        agents=[khaled, omar, ziad],
        tasks=[planning, development, infrastructure, review],
        process=Process.sequential,
        verbose=False
    )

    return str(crew.kickoff())
