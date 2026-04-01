## AI Research Agent (Gemini + LangChain)

A small CLI “research agent” that uses **Google Gemini** via LangChain to answer a question and return a **strict JSON** response matching a schema.

It can optionally use tools to:
- **Search the web** (DuckDuckGo)
- **Lookup Wikipedia**
- **Save the output** to a local text file

### What it does
- Prompts you for a research query in the terminal
- Runs a tool-calling agent with Gemini
- Prints a JSON object with:
  - `topic`
  - `summary`
  - `sources` (list)
  - `tools_used` (list)

### Project layout
- `main.py`: CLI entrypoint + agent setup (Gemini-only)
- `tools.py`: tool definitions (search, wikipedia, save-to-file)
- `tests/`: pytest tests (offline/unit tests)
- `requirements.txt`: Python dependencies

## Requirements
- **Python 3.9+** (recommended: **Python 3.10+**)
  - If you run Python 3.9 you may see Google library *FutureWarning*s (non-fatal).

## Setup

### 1) Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 2) Configure environment variables

Create a local `.env` (this repo ignores it via `.gitignore`).

Minimum:

```dotenv
GOOGLE_API_KEY=your_gemini_api_key
```

Optional:

```dotenv
GEMINI_MODEL=gemini-2.5-flash
GEMINI_MAX_RETRIES=0
```

Notes:
- `ChatGoogleGenerativeAI` reads **`GOOGLE_API_KEY`** (or alternatively `GEMINI_API_KEY`).
- `GEMINI_MAX_RETRIES` controls retry behavior on transient failures/quota issues.

## Run the app

```bash
python main.py
```

You’ll be prompted:

```text
What can I help you research?
```

Then the agent runs and prints JSON.

## Run tests

```bash
python -m pytest -q
```

The tests are designed to be **offline** (they do not call Gemini or external network services).

## Troubleshooting

### Gemini quota / billing (HTTP 429 / ResourceExhausted)
If you see errors like “quota exceeded” / “ResourceExhausted 429”, your Google project currently has insufficient quota/credits for the model you’re using.

What you can do:
- Check your Gemini API quota/billing status in Google AI Studio / Google Cloud
- Try a different `GEMINI_MODEL` that your account/project has access to
- Keep `GEMINI_MAX_RETRIES=0` to fail fast (avoids long retry waits)

### DuckDuckGo search dependency
`tools.py` uses `DuckDuckGoSearchRun`, which relies on the `ddgs` package (already included in `requirements.txt`).