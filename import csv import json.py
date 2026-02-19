import csv
import json

csv_file = 'Abos.csv'
side_file = 'youtube_abos.side'
output_file = 'youtube_abos_updated.side'

# URLs aus CSV einlesen
urls = []
with open(csv_file, 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    next(reader) # Header überspringen
    for row in reader:
        if len(row) >= 2:
            urls.append({"url": row[1]})

# Ziel-String formatieren
target_value = "return " + json.dumps(urls).replace('"', '\\"')

# Side-Datei laden und aktualisieren
with open(side_file, 'r', encoding='utf-8') as f:
    side_data = json.load(f)

side_data['tests'][0]['commands'][0]['target'] = target_value

# Aktualisierte Datei speichern
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(side_data, f, indent=2)

print("Vorgang abgeschlossen. Datei 'youtube_abos_updated.side' wurde erstellt.")
