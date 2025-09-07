from langchain_core.prompts import (
    ChatPromptTemplate,
    HumanMessagePromptTemplate,
    MessagesPlaceholder,
)
from app.jobs.models import State, QueryOutput
from app.core.constants import SYSTEM_PROMPT
from app.jobs.sql.database import Database
from langchain.memory import ConversationBufferMemory
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import asyncio
import os
from langchain_community.tools.sql_database.tool import QuerySQLDatabaseTool

load_dotenv()

memory = ConversationBufferMemory(return_messages=True)

# Load API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Initialize LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.5,
    api_key=GEMINI_API_KEY,
)

# Wrap and connect database
db_wrapper = Database("bhg.db")
db = db_wrapper.connect_db()

# Create query prompt template
query_prompt_template = ChatPromptTemplate.from_messages(
    [
        HumanMessagePromptTemplate.from_template(SYSTEM_PROMPT),
        MessagesPlaceholder(variable_name="chat_history"),
        HumanMessagePromptTemplate.from_template("question: {question}"),
    ]
)

# Keep the class but modify the method to accept dependencies


class SqlQuery:
    """_summary_"""

    async def query_and_execute(state: State) -> dict:
        """_summary_

        Args:
            state (State): _description_

        Returns:
            dict: _description_
        """
        # Build prompt
        prompt = await asyncio.to_thread(
            query_prompt_template.invoke,
            {
                "dialect": "sqlite",
                "top_k": 10,
                "table_info": db.get_table_info(),
                "question": state["question"],
                "chat_history": memory.chat_memory.messages,
            },
        )
        structured_llm = llm.with_structured_output(QueryOutput)
        result = await asyncio.to_thread(structured_llm.invoke, prompt)

        # Execute SQL
        execute_tool = QuerySQLDatabaseTool(db=db)
        sql_query = result["query"]
        query_result = await asyncio.to_thread(execute_tool.invoke, sql_query)

        return {"result": query_result, "query": result}
