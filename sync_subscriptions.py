import copy
import csv
import json
import os

# Configuration: Update these paths if necessary
CSV_FILE = "Abos.csv"
SIDE_TEMPLATE_FILE = "youtube_automation.side"
BATCH_SIZE = 100


def sync_subscriptions():
    """
    Reads YouTube channel URLs from a Google Takeout CSV file and
    updates the Selenium IDE (.side) project file, splitting it into
    multiple batch files if there are many subscriptions.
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

        total_urls = len(urls)
        print(f"Successfully read {total_urls} subscriptions from {CSV_FILE}.")
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    # 2. Load the Selenium IDE (.side) template
    if not os.path.exists(SIDE_TEMPLATE_FILE):
        print(
            f"Error: Selenium project template file '{SIDE_TEMPLATE_FILE}' not found."
        )
        return

    try:
        with open(SIDE_TEMPLATE_FILE, "r", encoding="utf-8") as f:
            template_data = json.load(f)
    except Exception as e:
        print(f"Error reading template: {e}")
        return

    # 3. Create Batches
    for i in range(0, total_urls, BATCH_SIZE):
        batch_urls = urls[i : i + BATCH_SIZE]
        batch_num = (i // BATCH_SIZE) + 1
        output_filename = f"youtube_automation_part{batch_num}.side"

        # Create a deep copy of the template for this batch
        batch_data = copy.deepcopy(template_data)
        batch_data["name"] = f"YouTube Auto Abo - Part {batch_num}"

        # Prepare the JavaScript return statement
        target_value = "return " + json.dumps(batch_urls)

        # Update the 'subsList' command
        updated = False
        for test in batch_data.get("tests", []):
            if test.get("name") == "Alle Abonnieren":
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

        # Fallback if command not found by name
        if not updated and batch_data.get("tests"):
            batch_data["tests"][0]["commands"][0]["target"] = target_value

        # 4. Save the batch file
        try:
            with open(output_filename, "w", encoding="utf-8") as f:
                json.dump(batch_data, f, indent=2, ensure_ascii=False)
            print(f"Created '{output_filename}' with {len(batch_urls)} channels.")
        except Exception as e:
            print(f"Error saving {output_filename}: {e}")

    print(
        "\nSync complete! Import the generated .side files one by one into Selenium IDE."
    )
    print("It is recommended to run one part at a time to avoid browser issues.")


if __name__ == "__main__":
    sync_subscriptions()
