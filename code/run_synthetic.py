
import os
import sys

# Ensure Code directory is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from orchestrator import Orchestrator

def main():
    # Run on synthetic test dataset
    input_file = "synthetic_test.csv"
    output_file = "Code/synthetic_results.csv"
    
    # Path relative to project root
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_path = os.path.join(base_dir, input_file)
    output_path = os.path.join(base_dir, output_file)
    
    print(f"Running test on: {input_path}")
    print(f"Output to: {output_path}")

    orchestrator = Orchestrator(data_file=input_path, output_file=output_path)
    orchestrator.run()

if __name__ == "__main__":
    main()
