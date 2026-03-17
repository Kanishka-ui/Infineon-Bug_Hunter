"""
Orchestrator - Coordinates the bug hunting pipeline.
Processes samples and writes output.csv CONTINUOUSLY (row by row).
"""
import csv
import time
import os
import sys

from data_processor import DataProcessor
from agents import BugHunterAgent
from mcp_client import MCPClient
from config import OUTPUT_PATH


class Orchestrator:
    def __init__(self, data_file, output_file=None):
        self.data_processor = DataProcessor(data_file)
        self.output_file = output_file or OUTPUT_PATH
        
        # Initialize shared MCP client
        self.mcp_client = MCPClient()
        self.mcp_client.connect()
        
        # Initialize agent with shared MCP client
        self.agent = BugHunterAgent(mcp_client=self.mcp_client)

    def run(self):
        """
        Main pipeline execution.
        Writes each result to output.csv IMMEDIATELY after processing.
        """
        print("[Orchestrator] Loading dataset...")
        data = self.data_processor.load_data()

        if not data:
            print("[Orchestrator] No data found. Exiting.")
            return

        total = len(data)
        print(f"[Orchestrator] Loaded {total} samples. Starting analysis...")
        print(f"[Orchestrator] Output file: {os.path.abspath(self.output_file)}")
        print("-" * 80)

        # Output columns (ORDER MATTERS: ID, Bug Line, Explanation)
        fieldnames = ["ID", "Bug Line", "Explanation"]

        with open(self.output_file, mode='w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            csvfile.flush()

            processed = 0
            failed = 0

            for i, item in enumerate(data):
                item_id = item.get("ID", "?")
                print(f"\n[{i+1}/{total}] Processing ID={item_id}...")

                try:
                    result = self.agent.process_item(item)

                    # Ensure we write only the desired columns
                    row_to_write = {
                        "ID": result.get("ID", ""),
                        "Bug Line": result.get("Bug Line", ""),
                        "Explanation": result.get("Explanation", "")
                    }
                    
                    writer.writerow(row_to_write)
                    csvfile.flush()
                    os.fsync(csvfile.fileno())

                    if result.get("Bug Line") == "Unknown":
                        failed += 1
                    else:
                        processed += 1

                    print(f"  -> Bug Line: {result['Bug Line']}")
                    print(f"  -> Explanation: {result['Explanation'][:100]}...")
                    print(f"  -> SAVED to CSV.")

                except Exception as e:
                    failed += 1
                    print(f"  -> ERROR processing ID={item_id}: {e}")
                    writer.writerow({
                        "ID": item_id,
                        "Bug Line": "Error",
                        "Explanation": f"Processing failed: {str(e)[:200]}"
                    })
                    csvfile.flush()

        # Summary
        print("\n" + "=" * 80)
        print(f"[Orchestrator] PIPELINE COMPLETE")
        print(f"  Succeeded: {processed}/{total}")
        print(f"  Failed:    {failed}/{total}")
        print(f"  Output:    {os.path.abspath(self.output_file)}")
        print("=" * 80)
