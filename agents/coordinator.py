from crewai import Crew, Task, Process
from agents.khaled import create_khaled_agent
from agents.specialists import create_agent


def run_team_project(project: str):
    khaled = create_khaled_agent()
    omar = create_agent("OMAR")
    ziad = create_agent("ZIAD")

    planning = Task(
        description=f"KHALED, plan this project: {project}. Assign work to OMAR and ZIAD.",
        expected_output="A clear project plan.",
        agent=khaled
    )

    omar_work = Task(
        description=f"Review KHALED's plan for {project}. Give Full Stack Development recommendations, actions and risks.",
        expected_output="OMAR's specialist report.",
        agent=omar,
        context=[planning]
    )

    ziad_work = Task(
        description=f"Review KHALED's plan for {project}. Give DevOps recommendations, actions and risks.",
        expected_output="ZIAD's specialist report.",
        agent=ziad,
        context=[planning]
    )

    review = Task(
        description="KHALED, combine the project plan and both specialist reports. Include responsibilities, decisions, risks and next steps.",
        expected_output="A combined FortuneCode project report.",
        agent=khaled,
        context=[planning, omar_work, ziad_work]
    )

    crew = Crew(
        agents=[khaled, omar, ziad],
        tasks=[planning, omar_work, ziad_work, review],
        process=Process.sequential,
        verbose=False
    )

    return str(crew.kickoff())
