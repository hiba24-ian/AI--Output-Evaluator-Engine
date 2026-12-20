# AI Output Evaluator & QA Engine

A reproducible Python toolkit for evaluating generated text against explicit quality requirements in Arabic and English. It demonstrates evaluation engineering, backend development, offline testing and data persistence.

## Demo and development status

[Streamlit demo](https://ai-output-evaluator-engine.onrender.com) (free hosting may take time to wake up). The deployed version may lag behind this development branch. The features below describe this branch, not necessarily the deployed service.

## Architecture

```mermaid
flowchart TD
    A[Stored outputs / mock fixtures / opt-in live LLM] --> B[CLI]
    B --> E[Rule-based evaluator]
    C[Streamlit] --> E
    D[FastAPI] --> E
    B --> F[JSON and Markdown reports]
    B --> G[Optional SQLite history]
    G --> C
```

## Quick start (Python 3.10+)

From the repository root:

```bash
python main.py
python main.py --input data/test_cases.json --output reports/evaluation_results.json --threshold 0.8
```

The default mode evaluates stored outputs without external requests or API credentials.

### Offline mock mode

Create a local JSON object mapping every prompt in your chosen input dataset to a predefined response. For example, for a dataset containing only the first bundled case:

```json
{"Explain Quantum Computing in simple terms.": "Quantum computing uses qubits, unlike classical computers."}
```

Save as `mock.json` and run `python main.py --input your_cases.json --mock-responses mock.json`. Mock mode replaces stored outputs before evaluation. It is deterministic and does not measure live model performance.

### Optional live generation

The CLI supports an OpenAI-compatible chat-completions endpoint. Configure environment variables `LLM_API_ENDPOINT` (full HTTPS endpoint), `LLM_MODEL` and `LLM_API_KEY` through your local environment or secret manager. Never commit credentials. Only `python main.py --live-api` opts into external requests; these may incur charges and transmit prompts to the configured provider. Do not use confidential prompts. Mock and live modes are mutually exclusive. Live generation does not make the evaluator an LLM judge.

### Local history and dashboard

```bash
python main.py --history-db evaluation.sqlite3
python -m pip install -r requirements.txt
streamlit run app.py
```

Set `EVALUATION_HISTORY_DB` to the local database path in the environment before launching Streamlit to display the latest 20 aggregate runs read-only. History is disabled by default. SQLite stores counts, pass rates, thresholds, mode and timestamps, not prompts or credentials. JSON/Markdown reports can contain prompts; keep them private when necessary. Do not commit local databases or private reports.

### Local REST API

```bash
python -m pip install -r requirements-api.txt
python -m uvicorn src.api:app --host 127.0.0.1
```

Open http://127.0.0.1:8000/docs for interactive Swagger documentation. GET /health checks service availability; POST /evaluate accepts one case and returns structured JSON. Example request body:

```json
{
  "id": "ar-demo",
  "prompt": "Say hello in Arabic",
  "model_output": "مَرْحَبًا بك",
  "expected_keywords": ["مرحبا"],
  "min_length": 1,
  "keyword_threshold": 0.8
}
```

Expected: HTTP 200, result.passed true, semantic_accuracy_assessed false. Invalid input returns HTTP 422. A failed evaluation is still a valid HTTP 200 response. The API does not generate model outputs or persist requests. It has no authentication and is intended for local use only.

## Evaluation methodology

Each case contains id, prompt, model_output, expected_keywords and min_length. Keyword coverage is the fraction of unique normalized expected phrases found as substrings in the normalized output (1.0 when no keywords are required). The default threshold is 0.8; allowed range is 0 to 1. Minimum length counts characters after whitespace normalization. Both checks must pass. Pass rate is passed cases divided by total cases (0 for an empty suite).

Matching uses Unicode NFC, case folding, and removal of selected Arabic vowel marks and tatweel; distinct Arabic letters remain distinct. Duplicate normalized keywords are counted once. These rules are explainable but can produce false positives, including negation and substring matches. They do not measure factuality, semantic equivalence, safety or hallucinations. Pass rate is not model accuracy.

## Tests and CI

```bash
python -m pip install -r requirements-api.txt
python -m unittest discover -s tests -v
```

The API tests require the optional dependencies above. GitHub Actions runs tests on Python 3.10 and 3.12 and a CLI smoke test. Tests use offline fixtures or simulated transport rather than paid model calls. See [Actions](https://github.com/hiba24-ian/AI--Output-Evaluator-Engine/actions) for actual run status.

## Author

**Hiba Almamoori**
