import os
import re
import urllib.request
import feedparser
from internetarchive import upload, get_item

RSS_URL = "https://vertuschung-beenden.de/feed/mp3/"
ITEM_ID = "vertuschung-beenden-podcast-archiv"

# Archive.org Login über die hinterlegten Secrets
config = {
    's3': {
        'access': os.environ.get('IA_ACCESS_KEY'),
        'secret': os.environ.get('IA_SECRET_KEY')
    }
}

print("Prüfe bestehende Dateien auf Archive.org...")
try:
    item = get_item(ITEM_ID)
    existing_files = [f["name"] for f in item.files]
except Exception:
    existing_files = []

feed = feedparser.parse(RSS_URL)
entries = list(reversed(feed.entries))
print(f"{len(entries)} Episoden im RSS-Feed gefunden.\n")

for idx, entry in enumerate(entries, start=1):
    audio_url = None
    for link in entry.get("enclosures", []):
        if "audio" in link.get("type", "") or link.get("href", "").endswith(".mp3"):
            audio_url = link.get("href")
            break
            
    if not audio_url:
        continue

    clean_title = re.sub(r'[\\/*?:"<>|]', "", entry.title).strip()
    filename = f"{idx:03d}_{clean_title}.mp3"

    if filename in existing_files:
        continue

    print(f"Lade neue Folge herunter: {filename}")
    try:
        urllib.request.urlretrieve(audio_url, filename)
    except Exception as e:
        print(f"Fehler Download: {e}")
        continue

    print(f"Lade hoch zum Internet Archive...")
    try:
        upload(
            identifier=ITEM_ID,
            files={filename: filename},
            config=config,
            metadata={
                "title": "Vertuschung beenden – Podcast Archiv",
                "creator": "Jakob Feisthauer und Katharina Kracht",
                "mediatype": "audio",
                "language": "ger",
                "collection": "opensource_audio"
            }
        )
        print("Erfolgreich übertragen!")
    except Exception as e:
        print(f"Fehler Upload: {e}")

    if os.path.exists(filename):
        os.remove(filename)

print("Synchronisation abgeschlossen.")
