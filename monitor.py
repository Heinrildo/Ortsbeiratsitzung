import urllib.request
import re
import json
import os
import smtplib
import ssl
from email.message import EmailMessage
from urllib.parse import urljoin

URL = "https://www.pfungstadt.de/buergerservice/amtliche-bekanntmachungen/"
DATEI = "bekanntmachungen.json"

# Webseite abrufen
req = urllib.request.Request(
    URL,
    headers={"User-Agent": "Mozilla/5.0"}
)

with urllib.request.urlopen(req, timeout=30) as response:
    html = response.read().decode("utf-8")

# Links zum Ortsbeirat Hahn suchen
links = re.findall(
    r'href=["\']([^"\']*einladung-obh-[^"\']*)["\']',
    html,
    re.IGNORECASE
)

links = sorted(set(urljoin(URL, link) for link in links))

print("Gefundene Sitzungseinladungen:", len(links))

# Bei null Treffern nicht den gespeicherten Stand loeschen
if not links:
    raise RuntimeError(
        "Keine Sitzungseinladungen gefunden. "
        "Bitte Webseite und Suchmuster pruefen."
    )

# Bereits bekannte Einladungen laden
if os.path.exists(DATEI):
    with open(DATEI, "r", encoding="utf-8") as f:
        bekannte = json.load(f)
else:
    bekannte = []

neue = [link for link in links if link not in bekannte]

if not neue:
    print("Keine neuen Sitzungseinladungen.")
else:
    print("Neue Sitzungseinladungen:", len(neue))

    # Zugangsdaten aus GitHub Secrets
    absender = os.environ["GMX_EMAIL"]
    passwort = os.environ["GMX_PASSWORD"]
    empfaenger = os.environ["NOTIFY_EMAIL"]

    # E-Mail erstellen
    nachricht = EmailMessage()
    nachricht["From"] = absender
    nachricht["To"] = empfaenger
    nachricht["Subject"] = "Neue Sitzungseinladung - Ortsbeirat Hahn"

    nachricht.set_content(
        "Die Stadt Pfungstadt hat neue Sitzungseinladungen "
        "veroeffentlicht:\n\n"
        + "\n".join(neue)
        + "\n\nQuelle: Stadt Pfungstadt"
    )

    # E-Mail verschicken
    context = ssl.create_default_context()

    with smtplib.SMTP("mail.gmx.net", 587, timeout=30) as server:
        server.starttls(context=context)
        server.login(absender, passwort)
        server.send_message(nachricht)

    print("E-Mail erfolgreich an SMTP-Server uebergeben.")

    # Erst nach erfolgreichem Versand als bekannt markieren
    bekannte = sorted(set(bekannte + neue))

    with open(DATEI, "w", encoding="utf-8") as f:
        json.dump(bekannte, f, indent=2)
