# Incident Log Analyzer

Compresses repetitive application logs and uses Google Gemini (`gemini-3.5-flash-lite`) via the `google-genai` SDK to generate a timeline, ranked root causes, and next steps.

## Links
- **GitHub Repository:** https://github.com/YuvrajSaxena/incident-log-analyzer
- **Live Web App (Render):** https://incident-log-analyzer-vtkh.onrender.com
- **Notebook:** `incident-log-analyzer.ipynb` (developed and tested in Google Colab)

## Engineering Decisions
- **Stack (`Python`, `Flask`, `Gunicorn`, `google-genai`):** Built a lightweight Flask web app served with Gunicorn on Render for quick browser testing, alongside a Google Colab notebook (`Untitled0.ipynb`) for interactive experimentation.
- **Model choice (`gemini-3.5-flash-lite`):** Chosen for fast response times and low cost/token overhead when summarizing incident timelines, root causes, and remediation steps.
- **Deterministic pre-processing (`re`, `collections.defaultdict`):** Used standard Python string/regex processing before calling the LLM so log compression is predictable, fast, and easy to explain.

## Logical Thinking
- **Normalizing & grouping repetitive logs:** Replaces dynamic numbers (`\d+`) with `<NUM>` and counts repeated `ERROR` and `WARN` patterns (`Nx: <pattern>`) so noisy bursts don't waste context or tokens.
- **Preserving stack traces:** Keeps `Traceback` / exception lines intact so diagnostic details aren't lost during compression.
- **Measured savings & edge cases:** Achieved up to **46.1%** size reduction on multi-line sample logs with repeated errors/warnings. Very short single-line inputs (like a single word) can produce a negative percentage because the summary header adds overhead—testing with multi-line incident logs gives meaningful compression and root-cause output.

## Security & Safety
- **No hardcoded keys or `.env` commits:** `GEMINI_API_KEY` is loaded from environment variables (`os.getenv` / `genai.Client()`) or Colab Secrets (`userdata.get`), never hardcoded in source files.
- **Repository hygiene:** `.gitignore` excludes `.env`, `__pycache__/`, and `*.pyc`, and secrets are configured directly in Render's Environment Variables rather than pushed to GitHub.

## How to Run & Test
1. **Live site:** Open `https://incident-log-analyzer-vtkh.onrender.com`, paste multi-line `ERROR`, `WARN`, and `Traceback` logs, and click **Analyze Incident**.
2. **Local setup:**
   ```bash
   pip install -r requirements.txt
   export GEMINI_API_KEY="your_api_key_here"
   gunicorn app:app
