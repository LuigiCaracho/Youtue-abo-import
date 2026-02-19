import csv
import json
import os
import sys

# Configuration: Update these paths if necessary
CSV_FILE = "Abos.csv"
SIDE_FILE = "youtube_automation.side"
OUTPUT_FILE = "youtube_automation_updated.side"


def sync_subscriptions():
    """
    Reads YouTube channel URLs from a Google Takeout CSV file and
    updates a Selenium IDE (.side) project file with the subscription list.
    """

    # 1. Load URLs from CSV
    if not os.path.exists(CSV_FILE):
        print(f"Error: CSV file '{CSV_FILE}' not found.")
        print(
            "Please ensure you have extracted 'Abos.csv' from your Google Takeout zip."
        )
        return

    urls = []
    try:
        with open(CSV_FILE, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)  # Skip header row: Channel Id, Channel URL, Channel Title
            for row in reader:
                if len(row) >= 2:
                    urls.append({"url": row[1]})

        print(f"Successfully read {len(urls)} subscriptions from {CSV_FILE}.")
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    # 2. Prepare the JavaScript return statement for Selenium IDE
    # We generate a JSON string of the URLs list. json.dump() later handles
    # the necessary escaping for the .side file format.
    target_value = "return " + json.dumps(urls)

    # 3. Load and update the Selenium IDE (.side) file
    if not os.path.exists(SIDE_FILE):
        print(f"Error: Selenium project file '{SIDE_FILE}' not found.")
        return

    try:
        with open(SIDE_FILE, "r", encoding="utf-8") as f:
            side_data = json.load(f)

        # Locate the command that initializes 'subsList'
        updated = False
        for test in side_data.get("tests", []):
            for command in test.get("commands", []):
                if (
                    command.get("value") == "subsList"
                    and command.get("command") == "executeScript"
                ):
                    command["target"] = target_value
                    updated = True
                    break
            if updated:
                break

        if not updated:
            print("Warning: Could not find the 'subsList' command in the .side file.")
            print("Falling back to updating the first command of the first test...")
            side_data["tests"][0]["commands"][0]["target"] = target_value

        # 4. Save the updated .side file
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(side_data, f, indent=2, ensure_ascii=False)

        print(f"Success! Created '{OUTPUT_FILE}' with {len(urls)} channels.")
        print("You can now import this file into the Selenium IDE browser extension.")

    except Exception as e:
        print(f"Error updating .side file: {e}")


if __name__ == "__main__":
    sync_subscriptions()
