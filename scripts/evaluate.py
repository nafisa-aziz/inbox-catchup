import json
import csv
from inbox_catchup.classify import OUTPUT_PATH

ANSWER_KEY_PATH = "data/labels/answer_key.csv"

def load_predictions():
    """Read the predictions file and return it as a list of dicts."""
    with open(OUTPUT_PATH, encoding="utf-8") as f:
        return json.load(f)

    

def load_answer_key():
    """Read the answer key and return {thread_id: category}."""
    answer_key = {}
    with open(ANSWER_KEY_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            answer_key[row["thread_id"]] = row["category"]
    return answer_key


def build_label_lookup():
    """Read the manifest and return {label: thread_id}."""
    pass


def compare(predictions, answer_key, label_lookup):
    """Join predictions with the answer key; return one row per thread."""
    pass


def print_report(rows):
    """Print accuracy, breakdowns and the list of misses."""
    pass


if __name__ == "__main__":
    predictions = load_predictions()
    answer_key = load_answer_key()
    print(f"Loaded {len(predictions)} predictions and {len(answer_key)} answer key entries.")
    print (answer_key["C3"])

  
