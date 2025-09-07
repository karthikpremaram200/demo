from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnablePassthrough
from app.jobs.models import State
from app.jobs.sql.query import write_query
from jobs.rag.similarity_search import VectorDB
from utils.helper import SqlRagAgent
from app.jobs.sql.query import execute_query

# Build state graph
graph = StateGraph(State)

# Define nodes
graph.add_node("start", RunnablePassthrough())
graph.add_node("write_query", write_query)
graph.add_node("retrieve_from_vector_db", VectorDB.similarity_search)
graph.add_node("execute_query", execute_query)
graph.add_node("make_decision", SqlRagAgent.make_decision)
graph.add_node("final_answer", SqlRagAgent.final_answer)

# Define graph flow
graph.set_entry_point("start")
graph.add_edge("start", "write_query")

graph.add_conditional_edges(
    "write_query",
    SqlRagAgent.make_decision,
    {
        "sql_query": "execute_query",
        "vector_db": "retrieve_from_vector_db",
    },
)

graph.add_edge("execute_query", "final_answer")
graph.add_edge("retrieve_from_vector_db", "final_answer")
graph.add_edge("final_answer", END)

# Compile into executable app
app = graph.compile()
