# DSA Tracker Agent

A multi-user DSA Tracker Agent that helps users log practice problems and track weak topics.

Built with LangGraph, Groq, SQLite, Pydantic, and Streamlit.

## Features

- Log DSA problems with Pydantic validation
- Track weak topics and struggling areas
- Schedule and list problems due for revision
- Preserve chat memory with `SqliteSaver`
- Summarize long conversations with `SummarizationMiddleware`
- Isolate users through `RunnableConfig` and the `thread_id`

## Project Structure

- `schemas.py` - Defines the validated `ProblemLog` data model
- `db.py` - Creates and manages the SQLite problems database
- `tools.py` - Provides LangChain tools for logging and reviewing problems
- `agent.py` - Configures the Groq model, middleware, memory, and LangGraph agent
- `app.py` - Provides the Streamlit chat interface

## Setup & Run

```bash
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project directory and add your Groq API key:

```text
GROQ_API_KEY=your_groq_api_key
```

Start the app:

```bash
streamlit run app.py
```

## Example Prompts

- I solved Two Sum using Python. It was Easy and took 20 minutes.
- What are my weak topics?
- What problems are due for revision?