#!/usr/bin/env python3
"""
make_report.py - Enhanced Analytical HTML Report for GraphQL Cop results
Author: Rohit Punne
"""

import json
import os
import webbrowser
from datetime import datetime

# -----------------------------
# Helper Functions
# -----------------------------
def severity_color(severity):
    colors = {
        "HIGH": "#ff4d4d",      # red
        "MEDIUM": "#ffc107",    # yellow
        "LOW": "#4da6ff",       # blue
        "INFO": "#8bc34a"       # green
    }
    return colors.get(severity.upper(), "#9e9e9e")

def remediation_for(title):
    """Auto-suggest remediation guidance based on issue type."""
    title = title.lower()
    if "introspection" in title:
        return "Disable introspection in production environments."
    if "csrf" in title or "get" in title:
        return "Allow GraphQL queries only via POST with JSON body."
    if "alias" in title or "batch" in title:
        return "Implement query depth and complexity limits."
    if "duplication" in title or "directive" in title:
        return "Add maxDepth/maxComplexity restriction in GraphQL engine."
    if "graphiql" in title:
        return "Disable GraphiQL interface for public access."
    if "trace" in title:
        return "Disable trace/debug mode in production."
    return "Review schema permissions and enforce authentication controls."

def calculate_security_score(results):
    """Compute risk-based security score considering only detected vulnerabilities."""
    weights = {"HIGH": 40, "MEDIUM": 20, "LOW": 10, "INFO": 5}
    total_weight = 0

    for item in results:
        # Only count confirmed or likely issues
        if item.get("result", True):  # treat missing 'result' as True
            sev = item.get("severity", "").upper()
            total_weight += weights.get(sev, 0)

    # Normalize to 0–100
    score = max(0, min(100, 100 - total_weight))
    return score

def summary_counts(results):
    """Return summary of issue counts by severity."""
    summary = {"HIGH": 0, "MEDIUM": 0, "LOW": 0, "INFO": 0}
    for r in results:
        sev = r.get("severity", "").upper()
        if sev in summary:
            summary[sev] += 1
    return summary

# -----------------------------
# Main HTML Report Generator
# -----------------------------
def generate_html_report(data, output_file="report.html"):
    # Handle nested JSON (some outputs may be wrapped in dicts)
    if isinstance(data, dict):
        if "results" in data:
            data = data["results"]
        elif "scan_results" in data:
            data = data["scan_results"]
        else:
            data = list(data.values())

    if not isinstance(data, list):
        raise ValueError("Unexpected JSON format — expected a list of results.")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    score = calculate_security_score(data)
    summary = summary_counts(data)

    # Choose color based on score
    score_color = "#8bc34a" if score >= 80 else "#ffc107" if score >= 50 else "#ff4d4d"

    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>GraphQL Cop - Security Analysis Report</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background-color: #0d1117;
                color: #f0f6fc;
                margin: 40px;
            }}
            h1 {{
                color: #58a6ff;
                text-align: center;
                margin-bottom: 10px;
            }}
            .timestamp {{
                text-align: center;
                color: #8b949e;
                margin-bottom: 20px;
            }}
            .score {{
                text-align: center;
                background-color: #161b22;
                color: {score_color};
                border-radius: 10px;
                padding: 12px;
                font-size: 1.3em;
                width: fit-content;
                margin: 10px auto 25px;
            }}
            .summary {{
                display: flex;
                justify-content: center;
                gap: 20px;
                margin-bottom: 30px;
            }}
            .badge {{
                background-color: #161b22;
                border: 1px solid #30363d;
                border-radius: 8px;
                padding: 10px 18px;
                text-align: center;
            }}
            .badge h3 {{
                margin: 0;
                color: #c9d1d9;
                font-size: 1em;
            }}
            .badge p {{
                font-size: 1.2em;
                margin: 5px 0 0;
                font-weight: bold;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                background: #161b22;
                border-radius: 10px;
                overflow: hidden;
            }}
            th, td {{
                padding: 12px 16px;
                border-bottom: 1px solid #30363d;
                text-align: left;
            }}
            th {{
                background-color: #21262d;
                color: #c9d1d9;
            }}
            tr:hover {{
                background-color: #21262d;
            }}
            .severity {{
                font-weight: bold;
                color: white;
                padding: 4px 8px;
                border-radius: 6px;
            }}
            .curl {{
                font-size: 0.85em;
                color: #8b949e;
                background-color: #0d1117;
                border: 1px solid #30363d;
                border-radius: 4px;
                padding: 4px;
                display: block;
                overflow-x: auto;
                white-space: pre-wrap;
            }}
            .remediation {{
                color: #9be9a8;
                font-size: 0.9em;
            }}
            .insight {{
                background-color: #161b22;
                border-left: 4px solid #58a6ff;
                padding: 15px;
                margin-top: 25px;
                border-radius: 8px;
                font-size: 0.95em;
            }}
        </style>
    </head>
    <body>
        <h1>GraphQL Cop - Security Analysis Report</h1>
        <div class="timestamp">Generated on: {timestamp}</div>
        <div class="score">Security Score: {score}/100</div>
        <div class="summary">
            <div class="badge"><h3>High Risk</h3><p style="color:#ff4d4d;">{summary['HIGH']}</p></div>
            <div class="badge"><h3>Medium Risk</h3><p style="color:#ffc107;">{summary['MEDIUM']}</p></div>
            <div class="badge"><h3>Low Risk</h3><p style="color:#4da6ff;">{summary['LOW']}</p></div>
            <div class="badge"><h3>Info</h3><p style="color:#8bc34a;">{summary['INFO']}</p></div>
        </div>

        <table>
            <tr>
                <th>Severity</th>
                <th>Title</th>
                <th>Description</th>
                <th>Impact</th>
                <th>Remediation</th>
                <th>cURL Verification</th>
            </tr>
    """

    for result in sorted(data, key=lambda x: x.get("severity", ""), reverse=True):
        sev = result.get("severity", "UNKNOWN").upper()
        color = severity_color(sev)
        html += f"""
            <tr>
                <td><span class="severity" style="background-color:{color}">{sev}</span></td>
                <td>{result.get('title', 'N/A')}</td>
                <td>{result.get('description', 'N/A')}</td>
                <td>{result.get('impact', 'N/A')}</td>
                <td class="remediation">{remediation_for(result.get('title', ''))}</td>
                <td><code class="curl">{result.get('curl_verify', 'N/A')}</code></td>
            </tr>
        """

    html += """
        </table>
        <div class="insight">
            <strong>🧠 Insights:</strong><br><br>
            • High risk GraphQL issues often include introspection, alias overloading, or query batching.<br>
            • Consider limiting query depth and complexity in your GraphQL server.<br>
            • Disable public GraphiQL/Playground interfaces to prevent information leakage.<br>
            • Enforce authentication checks on every resolver and mutation.<br>
            • Monitor real-time queries to detect excessive nesting or repetition.
        </div>
    </body>
    </html>
    """

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"✅ Report generated successfully: {output_file}")
    webbrowser.open(f"file://{os.path.abspath(output_file)}")

# -----------------------------
# Entry Point
# -----------------------------
def main():
    input_file = "results.json"
    if not os.path.exists(input_file):
        print("❌ Error: results.json not found. Run the scanner first.")
        return

    try:
        # Try multiple encodings for robustness
        with open(input_file, "r", encoding="utf-8-sig") as f:
            content = f.read().strip()
            if not content:
                raise ValueError("results.json is empty!")
            data = json.loads(content)

        generate_html_report(data)
    except Exception as e:
        print(f"❌ Failed to generate report: {e}")

if __name__ == "__main__":
    main()
