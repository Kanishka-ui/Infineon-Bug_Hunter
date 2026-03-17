"""
Main entry point for the Bug Hunter Agentic AI System.

Usage:
    python main.py
    
Reads samples.csv, processes each row through Gemini + MCP pipeline,
and writes output.csv with columns: ID, Bugline, Explanation.
"""
import os
import sys

# Ensure Code directory is in path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import DATASET_PATH, OUTPUT_PATH
from orchestrator import Orchestrator


def main():
    print("=" * 80)
    print("  AGENTIC BUG HUNTER - Infineon RDI Code Analysis")
    print("=" * 80)

    # Verify dataset exists
    dataset_path = os.path.abspath(DATASET_PATH)
    if not os.path.exists(dataset_path):
        print(f"ERROR: Dataset not found at: {dataset_path}")
        print("Expected: samples.csv in the parent directory")
        sys.exit(1)

    print(f"Dataset:  {dataset_path}")
    print(f"Output:   {os.path.abspath(OUTPUT_PATH)}")
    print()

    # Run the pipeline
    orchestrator = Orchestrator(
        data_file=dataset_path,
        output_file=OUTPUT_PATH
    )
    orchestrator.run()


if __name__ == "__main__":
    main()
