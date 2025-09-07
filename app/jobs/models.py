from typing_extensions import Annotated, TypedDict
from typing import Literal

class State(TypedDict):
    question: str
    query: str
    result: str
    answer: str
    
class QueryOutput(TypedDict):
    """Generated SQL query or natural language query"""

    query: Annotated[str, ..., "Syntactically valid SQL query or natural language query"]
    retrival : Literal ['sql_query', "vector_db"]