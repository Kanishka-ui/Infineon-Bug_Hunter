
"""
Simple Flask UI to upload CSV and run the Bug Hunter Pipeline.
Generates unique output files to avoid permission errors.
"""
import os
import secrets
import time
from flask import Flask, request, render_template_string, send_file, redirect, url_for

from orchestrator import Orchestrator
from config import OUTPUT_PATH

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
OUTPUT_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Bug Hunter AI</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f4f9; color: #333; margin: 0; padding: 20px; display: flex; justify-content: center; align-items: center; min-height: 100vh; }
        .container { background: white; padding: 40px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); width: 100%; max-width: 600px; text-align: center; }
        h1 { color: #2c3e50; margin-bottom: 20px; }
        .upload-section { margin: 30px 0; border: 2px dashed #bdc3c7; padding: 40px; border-radius: 8px; transition: border-color 0.3s; }
        .upload-section:hover { border-color: #3498db; }
        input[type="file"] { display: none; }
        label { background-color: #3498db; color: white; padding: 12px 24px; border-radius: 6px; cursor: pointer; transition: background-color 0.3s; font-weight: 600; display: inline-block; }
        label:hover { background-color: #2980b9; }
        button { background-color: #2ecc71; color: white; border: none; padding: 12px 24px; border-radius: 6px; cursor: pointer; font-size: 16px; font-weight: 600; margin-top: 20px; transition: background-color 0.3s; width: 100%; }
        button:hover { background-color: #27ae60; }
        .message { margin-top: 20px; padding: 15px; border-radius: 6px; text-align: left; }
        .success { background-color: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .error { background-color: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
        .download-btn { display: inline-block; margin-top: 10px; background-color: #28a745; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; font-weight: bold; }
        .download-btn:hover { background-color: #218838; }
        #file-name { margin-top: 15px; color: #7f8c8d; font-style: italic; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🐞 Bug Hunter AI</h1>
        <p>Upload your CSV file (columns: ID, Code, Context) to detect bugs.</p>
        
        {% if message %}
            <div class="message {{ status }}">
                <strong>{{ "Success!" if status == "success" else "Error:" }}</strong> {{ message }}
                {% if filename %}
                    <br><br>
                    <div style="text-align: center;">
                        <a href="{{ url_for('download_file', filename=filename) }}" class="download-btn">⬇️ Download Results CSV</a>
                    </div>
                {% endif %}
            </div>
        {% endif %}

        <form method="post" enctype="multipart/form-data">
            <div class="upload-section">
                <label for="csvFiles">📂 Choose CSV File</label>
                <input type="file" id="csvFiles" name="csv_file" accept=".csv" required onchange="showFileName()">
                <div id="file-name">No file chosen</div>
            </div>
            <button type="submit">Start Analysis 🚀</button>
        </form>
    </div>

    <script>
        function showFileName() {
            var input = document.getElementById('csvFiles');
            var fileName = document.getElementById('file-name');
            if (input.files.length > 0) {
                fileName.textContent = "Selected: " + input.files[0].name;
            } else {
                fileName.textContent = "No file chosen";
            }
        }
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "csv_file" not in request.files:
            return render_template_string(HTML_TEMPLATE, message="No file uploaded.", status="error")
        
        file = request.files["csv_file"]
        if file.filename == "":
            return render_template_string(HTML_TEMPLATE, message="No selected file.", status="error")
        
        if file and file.filename.endswith(".csv"):
            # Sanitize and save input file
            timestamp = int(time.time())
            safe_filename = file.filename.replace(" ", "_").replace(":", "")
            input_path = os.path.join(UPLOAD_FOLDER, f"{timestamp}_{safe_filename}")
            file.save(input_path)
            
            # Generate unique output path
            output_filename = f"results_{timestamp}.csv"
            output_path = os.path.join(OUTPUT_FOLDER, output_filename)
            
            try:
                # Run pipeline with SPECIFIC output path
                orch = Orchestrator(data_file=input_path, output_file=output_path)
                orch.run()
                
                return render_template_string(HTML_TEMPLATE, 
                                              message="Analysis complete! Your results are ready.", 
                                              status="success",
                                              filename=output_filename)
            except Exception as e:
                return render_template_string(HTML_TEMPLATE, message=str(e), status="error")
        
        return render_template_string(HTML_TEMPLATE, message="Invalid file type. Please upload a CSV.", status="error")

    return render_template_string(HTML_TEMPLATE)

@app.route("/download/<filename>")
def download_file(filename):
    filepath = os.path.join(OUTPUT_FOLDER, filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True, download_name=filename)
    return "File not found.", 404

if __name__ == "__main__":
    print(f"Starting Bug Hunter GUI on http://127.0.0.1:5000")
    print(f"Updates: generating unique output files in {OUTPUT_FOLDER}")
    app.run(debug=True, port=5000)
