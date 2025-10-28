#!/usr/bin/env python3
"""
make_report.py - Generate a simple HTML report from GraphQL Cop scan results.
"""

import json
import os
import webbrowser
from datetime import datetime

def severity_color(severity):
    """Return color code for each severity level."""
    colors = {
        "HIGH": "#ff4d4d",      # red
        "MEDIUM": "#ffc107",    # yellow
        "LOW": "#4da6ff",       # blue
        "INFO": "#8bc34a"       # green
    }
    return colors.get(severity.upper(), "#9e9e9e")


def generate_html_report(data, output_file="report.html"):
    """Generate HTML file from JSON scan results."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>GraphQL Cop Security Report</title>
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
            }}
            .timestamp {{
                text-align: center;
                color: #8b949e;
                margin-bottom: 30px;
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
        </style>
    </head>
    <body>
        <h1>GraphQL Cop Security Report</h1>
        <div class="timestamp">Generated on: {timestamp}</div>
        <table>
            <tr>
                <th>Severity</th>
                <th>Title</th>
                <th>Description</th>
                <th>Impact</th>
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
                <td><code class="curl">{result.get('curl_verify', 'N/A')}</code></td>
            </tr>
        """

    html += """
        </table>
    </body>
    </html>
    """

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"✅ Report generated successfully: {output_file}")
    # Automatically open the report in default browser
    webbrowser.open(f"file://{os.path.abspath(output_file)}")


def main():
    input_file = "results.json"
    if not os.path.exists(input_file):
        print("❌ Error: results.json not found. Run the scanner first:")
        print("   python graphql-cop.py -t <target> -o json > results.json")
        return

    try:
        # utf-8-sig handles BOM headers automatically
        with open(input_file, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        generate_html_report(data)
    except Exception as e:
        print(f"❌ Failed to generate report: {e}")


if __name__ == "__main__":
    main()
