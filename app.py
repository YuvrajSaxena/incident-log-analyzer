import os
import re
from collections import defaultdict
from flask import Flask, request, render_template_string
from google import genai

app = Flask(__name__)

HTML = """
<!doctype html>
<html>
<head><title>Incident Log Analyzer</title></head>
<body style="font-family: sans-serif; max-width: 800px; margin: 40px auto;">
  <h2>Incident Log Analyzer</h2>
  <form method="post">
    <textarea name="logs" rows="10" style="width: 100%;" placeholder="Paste logs here...">{{ logs }}</textarea><br><br>
    <button type="submit">Analyze Incident</button>
  </form>
  {% if saved is not none %}
    <h3>Compression: {{ saved }}% smaller</h3>
    <pre style="background: #f4f4f4; padding: 12px;">{{ condensed }}</pre>
    <h3>Analysis</h3>
    <pre style="background: #eef6ff; padding: 12px; white-space: pre-wrap;">{{ analysis }}</pre>
  {% endif %}
</body>
</html>
"""

def compress_logs(raw_text: str):
    lines = [ln.rstrip() for ln in raw_text.splitlines() if ln.strip()]
    if not lines:
        return 0.0, ""
    patterns = defaultdict(int)
    traces = []
    in_trace = False
    for line in lines:
        if line.startswith("Traceback"):
            in_trace = True
            traces.append(line)
        elif in_trace and (line.startswith("  ") or "Error" in line or "Exception" in line):
            traces.append(line)
            if "Error" in line or "Exception" in line:
                in_trace = False
        else:
            in_trace = False
            if "ERROR" in line or "WARN" in line:
                norm = re.sub(r"\d+", "<NUM>", line)
                patterns[norm] += 1

    condensed = f"Total lines: {len(lines)}\n"
    for pat, cnt in patterns.items():
        condensed += f"- {cnt}x: {pat}\n"
    if traces:
        condensed += "Trace:\n" + "\n".join(traces)

    saved = round((1 - len(condensed) / len(raw_text)) * 100, 1)
    return saved, condensed

@app.route("/", methods=["GET", "POST"])
def index():
    logs = ""
    saved = None
    condensed = ""
    analysis = ""
    if request.method == "POST":
        logs = request.form.get("logs", "")
        saved, condensed = compress_logs(logs)
        if logs.strip():
            client = genai.Client()
            prompt = (
                "Analyze these condensed incident logs and return:\n"
                "1. Timeline\n2. Ranked Root Causes\n3. Next Steps\n\n"
                + condensed
            )
            resp = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
            analysis = resp.text or ""
    return render_template_string(HTML, logs=logs, saved=saved, condensed=condensed, analysis=analysis)
