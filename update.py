"""Robot quotidien : lit les flux RSS et écrit news.json (titre, lien, source)."""
import datetime, itertools, json, urllib.request
import xml.etree.ElementTree as ET

FLUX = [  # (rubrique, source, adresse)
    ("Streetwear", "Highsnobiety", "https://www.highsnobiety.com/feed/"),
    ("Sneakers", "Hypebeast", "https://hypebeast.com/footwear/feed"),
    ("Sport", "L'Équipe", "https://dwh.lequipe.fr/api/edito/rss?path=/"),
    ("Jeux vidéo", "jeuxvideo.com", "https://www.jeuxvideo.com/rss/rss.xml"),
]

listes = []
for rubrique, source, url in FLUX:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 DropDuJour"})
        racine = ET.fromstring(urllib.request.urlopen(req, timeout=20).read())
        items = [{"rubrique": rubrique, "source": source,
                  "titre": (i.findtext("title") or "").strip(),
                  "lien": (i.findtext("link") or "").strip()}
                 for i in racine.iter("item")][:12]
        print(source, len(items), "articles")
        listes.append(items)
    except Exception as e:
        print("ECHEC", source, e)

articles = [a for groupe in itertools.zip_longest(*listes) for a in groupe if a]
if not articles:
    raise SystemExit("Aucun article : news.json n'est pas modifié.")
maj = "Mis à jour le " + datetime.date.today().strftime("%d/%m/%Y")
with open("news.json", "w", encoding="utf-8") as f:
    json.dump({"maj": maj, "articles": articles}, f, ensure_ascii=False, indent=1)
