"""
8.1 User Interface Module

Streamlit web application for the AI-Powered SQL Database Chat Assistant
using LangChain, Groq LLM, SQLAlchemy, and SQLite / MySQL.
"""

import os

import streamlit as st
from dotenv import load_dotenv

from src.agent import build_sql_agent, validate_user_query
from src.callbacks import create_streamlit_callback
from src.database import (
    LOCAL_DB,
    MYSQL_DB,
    configure_database,
    get_schema_summary,
)
from src.llm import FALLBACK_MODELS, create_groq_llm, list_groq_models


@st.cache_data(ttl=300, show_spinner=False)
def _cached_groq_models(api_key: str):
    """Cache the live model list from Groq for 5 minutes."""
    return list_groq_models(api_key)

# Load environment variables from .env (if present)
load_dotenv()

st.set_page_config(
    page_title="SQL Database Chat Assistant",
    page_icon="💬",
    layout="wide",
)

st.title("💬 AI-Powered SQL Database Chat Assistant")
st.caption("Ask questions in natural language using LangChain, Groq LLM, SQLite, and MySQL.")

SAMPLE_QUERIES = [
    "Show all students with marks above 90",
    "How many students are in Data Science class?",
    "What is the average marks for each class?",
    "List the top 3 students by marks",
]

# ---------------------------------------------------------------------------
# Sidebar Configuration
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Configuration")

    db_choice = st.radio(
        label="Choose Database",
        options=[
            "Use SQLite 3 Database (student.db)",
            "Connect to MySQL Database",
        ],
    )

    mysql_host = mysql_user = mysql_password = mysql_db = None
    mysql_port = 3306

    if db_choice == "Connect to MySQL Database":
        db_uri = MYSQL_DB
        mysql_host = st.text_input("MySQL Host", value="localhost")
        mysql_port = st.number_input("MySQL Port", value=3306, min_value=1, max_value=65535)
        mysql_user = st.text_input("MySQL Username", value="root")
        mysql_password = st.text_input("MySQL Password", type="password")
        mysql_db = st.text_input("Database Name")
    else:
        db_uri = LOCAL_DB

    st.divider()

    env_api_key = os.getenv("GROQ_API_KEY", "").strip()
    if env_api_key == "your_groq_api_key_here":
        env_api_key = ""
    api_key = st.text_input(
        label="Groq API Key",
        value=env_api_key,
        type="password",
        help="Loaded from GROQ_API_KEY in .env if available.",
    )

    model_options = FALLBACK_MODELS
    model_status = None
    if api_key:
        try:
            model_options = _cached_groq_models(api_key)
            model_status = f"Loaded {len(model_options)} available models from your Groq account."
        except Exception as exc:
            model_options = FALLBACK_MODELS
            model_status = f"Could not fetch live model list ({exc}). Using fallback defaults."

    model_name = st.selectbox(
        label="Groq Model",
        options=model_options,
        index=0,
        help="Models are automatically fetched from your Groq account once an API key is provided.",
    )
    if model_status:
        st.caption(model_status)

    st.divider()

    st.subheader("Sample Questions")
    selected_sample = None
    for q in SAMPLE_QUERIES:
        if st.button(q, use_container_width=True):
            selected_sample = q

    st.divider()

    if st.button("Clear Chat History", use_container_width=True):
        st.session_state["messages"] = [
            {"role": "assistant", "content": "Chat cleared. How can I help you query your database?"}
        ]
        st.rerun()

# ---------------------------------------------------------------------------
# Initialize Database & Agent
# ---------------------------------------------------------------------------
if not api_key:
    st.info("Enter your **Groq API Key** in the sidebar (or set `GROQ_API_KEY` in `.env`) to start chatting.")
    st.stop()

if db_uri == MYSQL_DB and not all([mysql_host, mysql_user, mysql_password, mysql_db]):
    st.info(
        "Fill in **MySQL Host**, **Username**, **Password**, and **Database Name** in the sidebar to connect, "
        "or switch to **Use SQLite 3 Database (student.db)** to chat with the built-in sample data with no password needed."
    )
    st.stop()

try:
    db = configure_database(
        db_uri=db_uri,
        mysql_host=mysql_host,
        mysql_user=mysql_user,
        mysql_password=mysql_password,
        mysql_db=mysql_db,
        mysql_port=int(mysql_port),
    )
except Exception as exc:
    st.error(f"Database connection error: {exc}")
    st.stop()

# Show detected schema inside the sidebar
with st.sidebar:
    with st.expander("Database Schema", expanded=False):
        try:
            schema = get_schema_summary(db)
            if not schema:
                st.write("No tables found.")
            for table, cols in schema.items():
                st.markdown(f"**{table}**")
                for col in cols:
                    st.caption(f"• {col}")
        except Exception as exc:
            st.caption(f"Could not read schema: {exc}")

try:
    llm = create_groq_llm(api_key=api_key, model_name=model_name)
    agent = build_sql_agent(llm=llm, db=db)
except Exception as exc:
    st.error(f"Agent initialization error: {exc}")
    st.stop()

# ---------------------------------------------------------------------------
# Chat History & Interaction
# ---------------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {"role": "assistant", "content": "Hi! Ask me anything about your database in plain English."}
    ]

for msg in st.session_state["messages"]:
    st.chat_message(msg["role"]).write(msg["content"])

user_query = st.chat_input("Ask anything from the database...") or selected_sample

if user_query:
    try:
        validated_query = validate_user_query(user_query)
    except ValueError as exc:
        st.warning(str(exc))
        st.stop()

    st.session_state["messages"].append({"role": "user", "content": validated_query})
    st.chat_message("user").write(validated_query)

    with st.chat_message("assistant"):
        streamlit_callback = create_streamlit_callback(st.container())
        try:
            result = agent.invoke(
                {"input": validated_query},
                config={"callbacks": [streamlit_callback]},
            )
            response = result.get("output", str(result)) if isinstance(result, dict) else str(result)
        except Exception as exc:
            response = f"Sorry, I encountered an error while answering that query: {exc}"
        st.session_state["messages"].append({"role": "assistant", "content": response})
        st.write(response)
