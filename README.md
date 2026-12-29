# QueryFlow

A multi-agent data analyst built with **LangGraph**, **LangChain**, and **Groq** that routes natural-language requests between a **SQL Analyst** agent and an **ETL Analyst** agent.

## How It Works

The entry graph (`agents/data_agent.py`) uses an LLM router to classify each user request and route it to the appropriate agent:

- **SQL Analyst (`agents/sql_analyst.py`)**:
  1. Curates the user's natural-language question.
  2. Inspects the PostgreSQL `public` schema and fetches sample rows (`utils/database.py`).
  3. Generates a PostgreSQL query (defaulting to `LIMIT 10` unless specified).
  4. Runs an LLM safety judge to reject data-modifying statements (`INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `TRUNCATE`, `CREATE`).
  5. Executes the query and turns the results into a concise natural-language answer.

- **ETL Analyst (`agents/etl_analyst.py`)**:
  - **Extract & Load**: Fetches JSON data from an API URL and saves it as `csv`, `json`, or `parquet` (`utils/etl_tools.py`).
  - **Transform & Load**: Reads sample rows from a local dataset, generates Pandas transformation code with an LLM, executes it, and saves the transformed output.

## Architecture Diagrams

| Router Agent | SQL Analyst | ETL Analyst |
| --- | --- | --- |
| ![Router Graph](images/data_agent_graph.png) | ![SQL Analyst Graph](images/sql_analyst_graph.png) | ![ETL Analyst Graph](images/etl_analyst_graph.png) |

## Project Structure

```text
queryFlow/
├── agents/
│   ├── data_agent.py     # Top-level router graph
│   ├── sql_analyst.py    # Natural-language to SQL workflow
│   └── etl_analyst.py    # API extraction & Pandas transformation agent
├── data/                 # Sample ride-share CSVs + extract/transform outputs
├── images/               # Rendered LangGraph diagrams
├── Models/
│   └── schema.py         # Pydantic state & structured output schemas
├── utils/
│   ├── database.py       # PostgreSQL schema inspection & query runner
│   ├── etl_tools.py      # Extract/load, context preview, and code execution
│   └── llm_pick.py       # Groq LLM selector (openai/gpt-oss-20b)
├── feedDB.py             # Creates tables and loads sample CSVs into PostgreSQL
├── main.py               # Entry point with example queries
├── pyproject.toml        # Project dependencies (Python >= 3.13)
└── uv.lock               # Locked dependency versions
```

## Setup

### 1. Prerequisites
- Python **3.13+**
- [uv](https://docs.astral.sh/uv/) (recommended) or `pip`
- A running **PostgreSQL** instance
- A **Groq API key**

### 2. Install Dependencies

```bash
uv sync
```

### 3. Configure Environment Variables

Create a `.env` file in the project root with:

```env
GROQ_API_KEY=your_groq_api_key
host=localhost
port=5432
database=your_database_name
user=your_db_user
password=your_db_password
```

### 4. Load Sample Data (Optional)

The `data/` directory contains synthetic ride-share data (`users`, `vehicles`, `rides`, `payments`, `ratings`). To create the tables and load them into PostgreSQL:

```bash
uv run python feedDB.py
```

## Usage

Run the default SQL Analyst example:

```bash
uv run python main.py
```

To test the ETL extraction or transformation flows, uncomment the corresponding `run_agent(...)` calls in `main.py` and adjust any file paths for your machine.

## Security Note

This project is intended for **local experimentation and learning**. Before exposing it to untrusted users or production databases:
- `utils/etl_tools.py` executes LLM-generated Python code directly via `exec()`.
- `utils/database.py` executes LLM-generated SQL gated only by an LLM judge—connect with a **read-only PostgreSQL role** and add proper identifier/query validation if used beyond local demos.
