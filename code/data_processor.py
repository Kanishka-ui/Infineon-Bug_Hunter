import csv
import os

class DataProcessor:
    """Reads input CSV with columns: ID, Code, Context."""

    REQUIRED_COLUMNS = {"ID", "Code", "Context"}

    def __init__(self, filepath):
        self.filepath = filepath

    def load_data(self):
        """Reads the CSV file and returns a list of dictionaries."""
        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"File not found: {self.filepath}")

        data = []
        try:
            with open(self.filepath, mode='r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                # Validate columns
                if reader.fieldnames:
                    headers = set(reader.fieldnames)
                    missing = self.REQUIRED_COLUMNS - headers
                    if missing:
                        print(f"[DataProcessor] WARNING: Missing columns: {missing}")
                        print(f"[DataProcessor] Found columns: {headers}")

                for row in reader:
                    data.append({
                        "ID": row.get("ID", "").strip(),
                        "Code": row.get("Code", ""),
                        "Context": row.get("Context", ""),
                    })
        except Exception as e:
            print(f"[DataProcessor] Error reading CSV: {e}")
            return []

        return data
