# AI-Powered SQL Database Chat Assistant using LangChain

A conversational AI application that lets users query **SQLite** and **MySQL** databases in plain English using **LangChain SQL Agents**, **Groq LLMs**, **SQLAlchemy**, and **Streamlit**.

## Features

- Natural language to SQL conversion with real-time agent reasoning visibility (`StreamlitCallbackHandler`)
- Support for both local **SQLite** (`student.db`, read-only mode) and external **MySQL** databases
- Sidebar schema explorer showing detected tables and column types
- Chat history management and quick sample queries
- Safety guardrails rejecting destructive SQL keywords (`DROP`, `DELETE`, `TRUNCATE`, `ALTER`)
- Environment variable support (`.env`) for API keys

## Project Structure

```text
sql-chat-assistant/
├── app.py              # 8.1 User Interface Module (Streamlit)
├── sqlite_setup.py     # Creates and seeds student.db (STUDENT table)
├── student.db          # Pre-populated local SQLite database
├── src/
│   ├── __init__.py
│   ├── database.py     # 8.2 Database Connection Module (SQLAlchemy + sqlite3 + MySQL)
│   ├── agent.py        # 8.3 SQL Agent Module (LangChain SQL Agent + SQLDatabaseToolkit)
│   ├── llm.py          # 8.4 LLM Integration Module (Groq LLM)
│   └── callbacks.py    # 8.5 Callback & Streaming Module (StreamlitCallbackHandler)
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
├── .gitignore
└── README.md
```

## Database Schema (`student.db`)

`STUDENT` table:

| Column  | Data Type   |
|---------|-------------|
| NAME    | VARCHAR(25) |
| CLASS   | VARCHAR(25) |
| SECTION | VARCHAR(25) |
| MARKS   | INT         |

## Quick Start

### 1. Create a virtual environment and install dependencies

```powershell
cd "C:\Users\Vikas S\.gemini\antigravity\scratch\sql-chat-assistant"
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure your Groq API Key

Copy `.env.example` to `.env` and add your key (or enter it directly in the Streamlit sidebar):

```powershell
copy .env.example .env
```

```env
GROQ_API_KEY=gsk_your_actual_key_here
```

### 3. (Optional) Re-initialize the local SQLite database

`student.db` is already generated with 15 sample student records. To reset it at any time:

```powershell
python sqlite_setup.py
```

### 4. Run the Streamlit app

```powershell
streamlit run app.py
```

## Example Queries

- *"Show all students with marks above 90"*
- *"How many students are in Data Science class?"*
- *"What is the average marks for each class?"*
- *"List the top 3 students by marks"*

## Notes on Groq Model Selection

The original project document references `Llama3-8B-8192`. Because Groq retired that model ID, the app defaults to **`llama-3.1-8b-instant`** and also lets you switch between `llama-3.3-70b-versatile` and `llama3-8b-8192` in the sidebar.

## Security Considerations

- Keep `.env` out of version control (already listed in `.gitignore`).
- Local SQLite connections use read-only URI mode (`?mode=ro`).
- For external MySQL connections, use a dedicated read-only database user in production.
- Destructive keywords (`DROP TABLE`, `DELETE FROM`, `TRUNCATE TABLE`, `ALTER TABLE`) are blocked by input validation in `src/agent.py`.

## Deployment Options

- **Frontend**: Streamlit Community Cloud or Azure App Service
- **Backend / API** (future enhancement): FastAPI + Docker containerization
- **Database Hosting**: AWS RDS, Azure SQL Database, or Google Cloud SQL
