# Incident Log Analyzer

## Overview
Compresses repetitive logs and uses Gemini (`gemini-3.5-flash-lite`) to return a timeline, root causes, and next steps.

## Engineering Decisions
- **Python & `google-genai`:** Uses Python (`re` and `collections.defaultdict`) for log compression and `google-genai` with `gemini-3.5-flash-lite` for incident analysis.

## Logical Thinking
- Groups repeated `ERROR`/`WARN` lines by normalizing numbers (`<NUM>`) and keeping stack traces so fewer tokens are sent to the model.

## Security & Safety
- Uses Colab Secrets / environment variables for `GEMINI_API_KEY` and keeps `.env` and raw keys out of GitHub.
