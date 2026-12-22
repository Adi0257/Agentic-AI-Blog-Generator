# Agentic AI Blog Generator (LangGraph + Groq + FastAPI)

An end-to-end **Agentic AI Blog Generation** service built with **LangGraph**, **LangChain**, **Groq LLMs**, and **FastAPI**. Given a topic (and an optional target language), the agentic workflow generates an SEO-friendly blog title, writes a detailed Markdown blog post, and conditionally routes the post for translation into **Hindi** or **French**. It also supports local visual debugging via **LangGraph Studio** (`langgraph dev`).

---

## Features

- **SEO Title & Detailed Content Generation**: Multi-step LangGraph pipeline (`title_creation -> content_generation`) that generates a structured Markdown blog post from any topic.
- **Conditional Multilingual Translation**: Routes generated content based on `current_language` (`hindi` or `french`) to translate both title and body while preserving tone, style, and Markdown formatting.
- **FastAPI REST Endpoint**: Exposes a `POST /blogs` endpoint for programmatic blog generation.
- **LangGraph Studio Ready**: Configured with `langgraph.json` (`blog_generator_agent`) for local development and graph visualization using `langgraph dev`.
- **Groq LLM Integration**: Uses `ChatGroq` (`openai/gpt-oss-20b`) configured with `reasoning_effort="low"` and `max_tokens=8192`.

---

## Architecture & Workflows

### 1. Topic-Only Graph (`usecase="topic"`)
```text
START ──▶ title_creation ──▶ content_generation ──▶ END
```

### 2. Multilingual Blog Graph (`usecase="language"`)
```text
                                                      ┌──(hindi)──▶ hindi_translation ──┐
START ──▶ title_creation ──▶ content_generation ──▶ route                               ├──▶ END
                                                      └──(french)─▶ french_translation ─┘
```

- **`title_creation`**: Generates a creative, SEO-friendly Markdown title for `state["topic"]`.
- **`content_generation`**: Generates a detailed Markdown blog breakdown for `state["topic"]`.
- **`route` / `route_decision`**: Inspects `state["current_language"]` and conditionally routes to `"hindi_translation"` or `"french_translation"`.
- **`translation`**: Translates both the blog title and content into the target language while keeping Markdown formatting intact.

---

## Project Structure

```text
bloggeneration/
├── app.py                              # FastAPI server & /blogs endpoint
├── langgraph.json                      # LangGraph Studio / CLI deployment config
├── pyproject.toml                      # Project metadata & uv dependencies
├── requirements.txt                    # Pip requirements
├── uv.lock                             # Locked dependency versions
├── README.md                           # Project documentation
└── src/
    ├── __init__.py
    ├── .env                            # Environment variables (GROQ_API_KEY, LANGCHAIN_API_KEY)
    ├── graph/
    │   ├── __init__.py
    │   └── graph_builder.py            # GraphBuilder (topic & language workflows)
    ├── llms/
    │   ├── __init__.py
    │   └── groqllm.py                  # ChatGroq client configuration
    ├── nodes/
    │   ├── __init__.py
    │   └── blog_node.py                # BlogNode (title, content, route, translation)
    └── state/
        ├── __init__.py
        └── blogstate.py                # Blog Pydantic model & BlogState TypedDict
```

---

## Tech Stack

- **Orchestration:** `langgraph`, `langchain`, `langchain-core`, `langchain-community`
- **LLM Provider:** `langchain-groq` (`openai/gpt-oss-20b`)
- **API Framework:** `fastapi`, `uvicorn`
- **Dev & Tracing:** `langgraph-cli[inmem]`, `watchdog`

---

## Prerequisites

- **Python 3.11+**
- **Groq API Key** — [Groq Console](https://console.groq.com/keys)
- **LangSmith / LangChain API Key** *(optional, for LangSmith tracing)* — [LangSmith](https://smith.langchain.com/)

---

## Setup & Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd bloggeneration
   ```

2. **Create and activate a virtual environment**
   ```bash
   # Using uv (recommended)
   uv venv
   .\.venv\Scripts\Activate.ps1   # Windows PowerShell
   # source .venv/bin/activate    # macOS / Linux

   # Or using standard venv
   python -m venv .venv
   ```

3. **Install dependencies**
   ```bash
   # With uv
   uv pip install -r requirements.txt

   # Or with pip
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   Create `src/.env` (and/or root `.env`) with your API keys:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   LANGCHAIN_API_KEY=your_langsmith_api_key_here
   ```

---

## Running the Application

### Option 1: Run the FastAPI Server
```bash
python app.py
```
The server starts on `http://0.0.0.0:8000`.

#### Example API Requests (`POST /blogs`)

**Generate an English blog (topic only):**
```bash
curl -X POST http://localhost:8000/blogs \
  -H "Content-Type: application/json" \
  -d '{"topic": "AI Infrastructure Engineer VS Gen AI Engineer"}'
```

**Generate & translate a blog (`hindi` or `french`):**
```bash
curl -X POST http://localhost:8000/blogs \
  -H "Content-Type: application/json" \
  -d '{"topic": "AI Infrastructure Engineer VS Gen AI Engineer", "language": "hindi"}'
```

**Sample Response:**
```json
{
  "data": {
    "topic": "AI Infrastructure Engineer VS Gen AI Engineer",
    "blog": {
      "title": "...",
      "content": "..."
    },
    "current_language": "hindi"
  }
}
```

### Option 2: Run with LangGraph Studio (`langgraph dev`)
From the project root (where `langgraph.json` is located):
```bash
langgraph dev
```
This starts the local LangGraph API server at `http://127.0.0.1:2024` and provides a Studio UI link to inspect and test `blog_generator_agent` interactively.
