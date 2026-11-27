import os
from datetime import datetime
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai_tools import SerperDevTool

# Load environment variables from a .env file if present
load_dotenv()

# Verify required API keys exist in the environment
if not os.getenv("OPENAI_API_KEY") or not os.getenv("SERPER_API_KEY"):
    raise EnvironmentError(
        "Both OPENAI_API_KEY and SERPER_API_KEY must be set in your environment."
    )

# Hardcode the LLM model directly in the code
llm = LLM(model="gpt-4.1-mini")

# 1. Initialize the search tool (automatically reads SERPER_API_KEY from env)
search_tool = SerperDevTool()

# 2. Define the Agents
researcher = Agent(
    role="Senior Tech News Researcher",
    goal="Uncover the top 3 most significant technology news stories from today.",
    backstory=(
        "You are an investigative tech journalist with a sharp eye for breaking "
        "developments in AI, software, hardware, and cybersecurity. You verify facts "
        "using live web searches and filter out clickbait."
    ),
    tools=[search_tool],
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

writer = Agent(
    role="Tech Newsletter Editor",
    goal="Transform raw tech news briefs into a crisp, numbered 5-line daily newsletter.",
    backstory=(
        "You are a concise, punchy newsletter writer known for distilling complex "
        "tech stories into single-line takeaways that busy executives can read in 15 seconds. "
        "You rely strictly on the research provided to you."
    ),
    tools=[],  # Explicitly no search tools
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

# 3. Define the Tasks
today_str = datetime.now().strftime("%B %d, %Y")

research_task = Task(
    description=(
        f"Search the web for the top 3 biggest technology news stories happening today ({today_str}). "
        "Focus on major product launches, AI breakthroughs, acquisitions, or industry shifts. "
        "Ensure the stories are current and distinct."
    ),
    expected_output=(
        "A clean, structured list of exactly 3 tech news stories. For each story, provide:\n"
        "- Headline\n"
        "- Source/Publication\n"
        "- A 2-sentence factual summary of what happened and why it matters."
    ),
    agent=researcher,
)

write_task = Task(
    description=(
        "Using ONLY the 3 news stories provided in the research context, write today's "
        "micro tech newsletter. Number each of the 3 stories (1., 2., 3.) and keep each "
        "story to a single line. Do not invent facts or add extra stories."
    ),
    expected_output=(
        "A newsletter formatted as EXACTLY 5 lines (no blank lines, no extra paragraphs):\n"
        f"Line 1: A catchy newsletter header including today's date ({today_str}).\n"
        "Line 2: 1. [Punchy 1-sentence summary of Story 1]\n"
        "Line 3: 2. [Punchy 1-sentence summary of Story 2]\n"
        "Line 4: 3. [Punchy 1-sentence summary of Story 3]\n"
        "Line 5: A brief 1-sentence sign-off tying today's tech theme together."
    ),
    agent=writer,
    context=[research_task],  # Explicitly hands the Researcher's output to the Writer
)

# 4. Assemble and Run the Sequential Crew
news_crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, write_task],
    process=Process.sequential,
    verbose=True,
)

if __name__ == "__main__":
    result = news_crew.kickoff()
    print("\n================ FINAL NEWSLETTER ================\n")
    print(result.raw)