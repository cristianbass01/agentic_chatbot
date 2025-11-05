from pydantic import BaseModel, Field

# --- API Input/Output Models ---

class Query(BaseModel):
    question: str
    session_id: str

class ClearHistory(BaseModel):
    session_id: str

class SearchInput(BaseModel):
    """Input schema for the Search tool."""
    query: str = Field(
        description="The search phrase or question to send to the search engine."
    )
    max_results: int = Field(
        description="The maximum number of search results to retrieve (MUST be an integer between 1 and 10, to manage token limits)."
    )