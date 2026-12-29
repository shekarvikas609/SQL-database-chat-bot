"""
8.3 SQL Agent Module

Builds the LangChain SQL Agent using SQLDatabaseToolkit to analyze
database schemas, interpret natural language intent, generate SQL queries,
and produce conversational answers.
"""

import re
from langchain_community.agent_toolkits.sql.base import create_sql_agent
from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase
from langchain_core.language_models import BaseChatModel

# Guardrail pattern to reject obvious destructive SQL keywords in user prompts.
DANGEROUS_SQL_PATTERN = re.compile(
    r"\b(DROP\s+TABLE|DROP\s+DATABASE|TRUNCATE\s+TABLE|DELETE\s+FROM|ALTER\s+TABLE)\b",
    re.IGNORECASE,
)

AGENT_PREFIX = """You are an AI-powered SQL database assistant designed to interact with a {dialect} database.
Given an input question, create a syntactically correct {dialect} query to run, then look at the results of the query and return the answer.
Unless the user specifies a specific number of examples they wish to obtain, always limit your query to at most {top_k} results.

Rules:
1. Always inspect the available tables and schema before writing a query.
2. Only execute read-only SELECT queries. Never modify, insert, update, or delete data (no INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE).
3. Double-check column names and SQL syntax before executing a query.
4. Present the final answer clearly in concise, conversational language.
"""


def validate_user_query(query: str) -> str:
    """Basic input validation and read-only safety check on user input."""
    cleaned = query.strip()
    if not cleaned:
        raise ValueError("Please enter a non-empty question.")
    if DANGEROUS_SQL_PATTERN.search(cleaned):
        raise ValueError(
            "Destructive SQL operations (DROP, DELETE, TRUNCATE, ALTER) are disabled for safety."
        )
    return cleaned


def build_sql_agent(llm: BaseChatModel, db: SQLDatabase):
    """Create a LangChain SQL agent using native tool calling."""
    toolkit = SQLDatabaseToolkit(db=db, llm=llm)
    return create_sql_agent(
        llm=llm,
        toolkit=toolkit,
        verbose=True,
        agent_type="tool-calling",
        prefix=AGENT_PREFIX,
        max_iterations=10,
        agent_executor_kwargs={"handle_parsing_errors": True},
    )
