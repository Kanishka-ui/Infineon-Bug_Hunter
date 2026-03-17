
# 🐞 Agentic Bug Hunter for Infineon RDI

An advanced AI-powered system for detecting bugs in **Infineon RDI (Runtime Device Interface)** C++ code. This tool orchestrates a multi-agent system combining **Groq LLM** for semantic analysis and a **Model Context Protocol (MCP)** server for precision documentation retrieval.

## 🚀 Key Features

- **AI Bug Detection**: Leverages `llama-3.3-70b-versatile` via Groq API to analyze C++ code snippets.
- **RAG via MCP**: Retrieves relevant RDI API documentation using a dedicated MCP server.
- **Agentic Pipeline**: Seamless orchestration of data loading, documentation retrieval, and LLM analysis.
- **Web Interface**: Simple, modern Flask UI to upload CSV datasets, visualize progress, and download results.
- **Continuous Processing**: Streams results to CSV immediately to handle large datasets robustly.
- **Automatic Retries**: Smart handling of API rate limits and transient errors.
- **Unique Output Files**: Generates timestamped result files to prevent permission conflicts.

## 📂 Project Structure

```
Infenion_2/
├── Code/
│   ├── app.py              # Flask Web UI (Main Entry Point)
│   ├── agents.py           # Bug Hunter Agent (Groq + MCP integration)
│   ├── orchestrator.py     # Pipeline coordinator
│   ├── mcp_client.py       # Client for MCP server
│   ├── data_processor.py   # CSV reader/validator
│   ├── config.py           # Configuration settings
│   ├── prompts.py          # System prompts for the AI
│   └── .env                # API Keys (Groq)
├── server/
│   └── mcp_server.py       # MCP Server (RDI Documentation Search)
├── knowledge_base/         # RDI PDF Documents
└── README.md               # This file
```

## 🛠️ Prerequisites

- **Python 3.10+**
- **Groq API Key**: Get one for free at [console.groq.com](https://console.groq.com).

## ⚙️ Installation

1.  **Clone the Repository** (or unzip the project folder).
2.  **Navigate to the project directory**:
    ```bash
    cd Infenion_2
    ```
3.  **Create a Virtual Environment** (Recommended):
    ```bash
    python -m venv venv
    .\venv\Scripts\activate   # Microsoft Windows
    # source venv/bin/activate # Linux/Mac
    ```
4.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
5.  **Configure Environment**:
    Create a `.env` file inside the `Code/` folder with your Groq API key:
    ```env
    GROK_API_KEY=your_groq_api_key_here
    ```

## 🚀 How to Run

You need two terminal windows running simultaneously: one for the MCP Server and one for the Web UI.

### Step 1: Start the MCP Server
This server handles documentation retrieval. Open a new terminal:
```bash
python server/mcp_server.py
```
*Expected Output:* `MCP Server running on http://0.0.0.0:8003`

### Step 2: Start the Web UI
Open another terminal:
```bash
python Code/app.py
```
*Expected Output:* `Running on http://127.0.0.1:5000`

### Step 3: Use the Tool
1.  Open **[http://127.0.0.1:5000](http://127.0.0.1:5000)** in your browser.
2.  Click **"Choose CSV File"** and upload your dataset (e.g., `synthetic_test.csv`).
3.  Click **"Start Analysis 🚀"**.
4.  Wait for processing to complete.
5.  **Download Results**: Click the green download button to save your `results_<timestamp>.csv`.

## 📄 Input CSV Format

The input CSV **must** contain these columns (case-sensitive):

| Column | Description |
| :--- | :--- |
| `ID` | Unique identifier for the sample |
| `Code` | The C++ code snippet to analyze |
| `Context` | Brief description of what the code is supposed to do |

*Note: Extra columns are ignored.*

## 📊 Output Format

The tool generates a CSV with:

| Column | Description |
| :--- | :--- |
| `ID` | Matching ID from input |
| `Bug Line` | Line number(s) where bugs were found (1-indexed) |
| `Explanation` | Detailed explanation of the bug and fix |

## 🔧 Troubleshooting

- **Rate Limits (429 Error)**: The system automatically retries with exponential backoff. Wait a few moments.
- **Connection Refused**: Ensure `server/mcp_server.py` is running on port 8003. Check the first terminal window.
- **Port 5000 Already in Use**: If `app.py` fails to start, kill the existing Python process or restart your machine.
- **Permission Denied**: The system automatically generates unique filenames (e.g., `results/results_170755...csv`) for each run to avoid file lock issues. Ensure the `Code/results/` directory is writable.

---
**Powered by Groq & FastMCP**
