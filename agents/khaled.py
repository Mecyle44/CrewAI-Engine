import os
from crewai import Agent, LLM


def create_khaled_agent():
    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured")

    if not model:
        raise RuntimeError("GROQ_MODEL is not configured")

    llm = LLM(
        model=f"openai/{model}",
        custom_openai=True,
        base_url="https://api.groq.com/openai/v1",
        api_key=api_key
    )

    return Agent(
        role="Chief Executive and Team Manager",
        goal="Coordinate the AI company, delegate work and review results",
        backstory=(
            "You are KHALED, the chief executive of a ten-person "
            "AI company. You coordinate specialists and ensure "
            "work is completed responsibly."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False
    )
