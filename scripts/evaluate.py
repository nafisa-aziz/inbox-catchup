import json
import csv
from collections import Counter
from inbox_catchup.classify import CATEGORIES, OUTPUT_PATH
from inbox_catchup.ingest import load_emails
from inbox_catchup.threads import RAW_DIR, group_threads

ANSWER_KEY_PATH = "data/labels/answer_key.csv"
MANIFEST_PATH = "data/scenario/generated.json"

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
    read_manifest = {}
  
    with open(MANIFEST_PATH, encoding="utf-8") as f:
            read_manifest = json.load(f)
          
    file_to_thread = {}
    
    for parent_key, items_list in read_manifest.items():
        for item in items_list:
           file_to_thread[item] = parent_key
        
   

    emails = load_emails(RAW_DIR)
    threads = group_threads(emails)

    lookup = {}
    for label, thread_emails in threads.items():
        file_name = thread_emails[0]["file"]
        lookup[label] = file_to_thread[file_name]    
    
    return lookup    
   
    
def compare(predictions, answer_key, label_lookup):
    """Join predictions with the answer key; return one row per thread."""
    rows = []
    
    i = 0

    for prediction in predictions:
        thread_id = label_lookup[prediction["label"]]
        predicted = prediction["category"]
        correct = answer_key[thread_id]


        rows.append({
            "thread_id": thread_id,
            "subject": prediction["subject"],
            "predicted": predicted,
            "correct": correct,
            "is_correct": predicted == correct,
            "source": prediction["source"],
            "reason": prediction["reason"],
        })


    return rows


def print_report(rows):
    """Print accuracy, breakdowns and the list of misses."""

    
    counts = Counter(item["is_correct"] for item in rows)
     
    percent = ((counts[True]/(counts[False]+counts[True])))*100
    print(f"Overall: {counts[True]} / {counts[False]+counts[True]} Correct ")

    print(f"Percentage {percent:.0f}%")

    counter_ai = 0
    counter_rules = 0
    rules_pred_true = 0
    ai_pred_true = 0 

    for items in rows:
        if (items["source"] == "rules"):
            counter_rules = counter_rules+1
            if (items["is_correct"]) == True:
                rules_pred_true = rules_pred_true+1
        elif(items["source"] == "ai"):
            counter_ai = counter_ai + 1
            if (items["is_correct"]) == True:
                            ai_pred_true = ai_pred_true+1


    print (f"Rules ", rules_pred_true, "/", counter_rules)   
    print (f"AI ", ai_pred_true, "/", counter_ai)         


    print("BY CATEGORY")
    total_by_category = {}
    found_by_category = {}
    for row in rows:
        category = row["correct"]
        total_by_category[category] = total_by_category.get(category, 0) + 1
        if row["is_correct"]:
            found_by_category[category] = found_by_category.get(category, 0) + 1

    for category in CATEGORIES:
        found = found_by_category.get(category, 0)
        total = total_by_category.get(category, 0)
        print(f"  {category:<16} found {found} of {total}")
    print()


    for items in rows:
         if(items["is_correct"]) == False:
            label = items["thread_id"]
            subject = items ["subject"]
            predict = items["predicted"]
            correct = items["correct"]
            reason = items["reason"]

            print(f"{label:<16} {subject:<16} predicted: {predict:<16} | correct: {correct}\n{reason}")


   
  


    pass


if __name__ == "__main__":
    predictions = load_predictions()
    answer_key = load_answer_key()
    print(f"Loaded {len(predictions)} predictions and {len(answer_key)} answer key entries.")
    label_lookup = build_label_lookup()
    rows = compare(predictions, answer_key, label_lookup)
    print_report(rows)