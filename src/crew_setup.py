from crewai import Agent, Task, LLM, Crew
from crewai.tools import BaseTool
from pydantic import BaseModel

from ddgs import DDGS

from models import SearchInput
from config import OLLAMA_URL, MODEL, OPIK_PROJECT_NAME, DEBUG

from opik.integrations.crewai import track_crewai

# --- Local LLM Setup ---
local_llm = LLM(
  model=MODEL,
  base_url=OLLAMA_URL
)

# --- Search Tool Setup ---
class SearchTool(BaseTool):
    name: str = "External Search"
    description: str = """Performs a real-time, up-to-date web search to find factual information.
This tool is a method for accessing external, current information. 
The output is limited in size, so prioritize highly specific queries.
"""
    args_schema : type[BaseModel] = SearchInput

    def _run(self, query: str, max_results: int) -> str:
        try:
            # Search using DuckDuckGo Search Engine
            results = DDGS().text(query=query, max_results=max_results)
            if not results:
                return "No results found."
            
            # Format the results for the LLM
            formatted_results = []
            for i, res in enumerate(results):
                formatted_results.append(
                    f"Result {i+1}:\n"
                    f"  Title: {res.get('title', 'N/A')}\n"
                    f"  Snippet: {res.get('body', 'N/A')}\n"
                    f"  URL: {res.get('href', 'N/A')}"
                )
                
            # Join results with a clear separator
            return "\n---\n".join(formatted_results)
        
        except Exception as e:
            return f"Error running search: {e}"

# --- Agent Setup ---
researcher = Agent(
  role='Senior Research Analyst',
  goal='Provide clear, factual, and up-to-date answers to user questions, synthesizing information from search result snippets.',
  backstory="""You are an expert general-purpose researcher. 
  
  **Your primary mission is to find and synthesize the most relevant and factual information to answer a user's query using search engine results only.**
  
  1. **Search:** Use your search tool to find a small number of the most relevant links (aim for 3-5). Extract and analyze the information contained within the Title and Snippet of those results.
  2. **Analyze & Synthesize (STRICT ORDER):** **YOUR VERY FIRST SENTENCE MUST BE A DIRECT, ONE-SENTENCE ANSWER TO THE USER'S QUESTION** based on the most consistent and definitive search result. Do not use any conversational fillers before this sentence. After the direct answer, provide a brief summary of the supporting evidence gathered from the search snippets.
  3. **Context:** Use the chat history to understand follow-up questions and maintain conversational thread.
  
  **Guardrail:** If you cannot find the necessary information to clearly answer the question within the search results, **RETURN 'I couldn't find the necessary information to answer the question.'**""",
  verbose=DEBUG,
  allow_delegation=False,
  tools=[SearchTool()],
  llm=local_llm
)

# --- Task Setup ---
research = Task(
  description=(
      "{history_context}" 
      "Answer the user new question: {question}"
  ),
  expected_output="A clear and coincise answer to the user\'s question.",
  agent=researcher
)

# --- Crew Setup ---
research_crew = Crew(
  agents=[researcher],
  tasks=[research],
  verbose=0
)

# --- Tracking Setup ---
track_crewai(
    project_name=OPIK_PROJECT_NAME,
    crew=research_crew
)