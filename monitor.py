import urllib.request
import re
import json
import os

URL = "https://www.pfungstadt.de/buergerservice/amtliche-bekanntmachungen/einladungen/"
DATEI = "bekanntmachungen.json"

# Webseite abrufen
req = urllib.request.Request(
    URL,
    headers={"User-Agent": "Mozilla/5.0"}
)

with urllib.request.urlopen(req, timeout=30) as response:
    html = response.read().decode("utf-8")

# Links zu Sitzungen des Ortsbeirats Hahn suchen
links = sorted(set(re.findall(
    r'href=["\']([^"\']*einladung-obh-[^"\']*)["\']',
    html,
    re.IGNORECASE
)))

print("Gefundene Sitzungseinladungen:", len(links))

# Bereits bekannte Einladungen laden
if os.path.exists(DATEI):
    with open(DATEI, "r", encoding="utf-8") as f:
        bekannte = json.load(f)
else:
    bekannte = []

# Neue Einladungen erkennen
neue = [link for link in links if link not in bekannte]

if neue:
    print("Neue Sitzungseinladungen gefunden:")
    for link in neue:
        print(link)
else:
    print("Keine neuen Sitzungseinladungen.")

# Aktuellen Stand speichern
with open(DATEI, "w", encoding="utf-8") as f:
    json.dump(links, f, indent=2)
