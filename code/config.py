"""
Configuration for the Bug Hunter Agentic AI System.
"""
import os
from dotenv import load_dotenv

# Load .env from the Code directory
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

# Groq API (LLM provider - OpenAI-compatible)
GROQ_API_KEY = os.getenv("GROK_API_KEY", "")  # env var name kept as user set it
GROQ_MODEL = "llama-3.3-70b-versatile"        # Fast, capable model on Groq

# MCP Server
MCP_SERVER_URL = "http://127.0.0.1:8003"

# Paths
DATASET_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "samples.csv")
OUTPUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output.csv")

# Agent Settings
MAX_RETRIES = 5
PER_REQUEST_DELAY = 2       # seconds to wait AFTER each successful call
RETRY_BASE_DELAY = 5        # base seconds for exponential backoff on rate limit
MCP_SEARCH_TOP_K = 5        # Number of docs to use from MCP results
