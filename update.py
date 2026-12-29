"""Robot quotidien : lit les flux RSS et écrit news.json (titre, lien, source)."""
import datetime, html, itertools, json, re, urllib.request
import xml.etree.ElementTree as ET

FLUX = [  # (rubrique, source, adresse)
    ("Streetwear", "Highsnobiety", "https://www.highsnobiety.com/feed/"),
    ("Sneakers", "Hypebeast", "https://hypebeast.com/footwear/feed"),
    ("Sport", "L'Équipe", "https://dwh.lequipe.fr/api/edito/rss?path=/"),
    ("Jeux vidéo", "jeuxvideo.com", "https://www.jeuxvideo.com/rss/rss.xml"),
]

def image(item):
    """Adresse de l'image fournie par le flux, ou "" s'il n'y en a pas."""
    for e in item.iter():
        nom = e.tag.split("}")[-1]
        url = e.get("url", "")
        media = e.get("type", "") + e.get("medium", "")
        if url.startswith("https://") and (nom == "thumbnail" or
                (nom in ("content", "enclosure") and ("image" in media or re.search(r"\.(jpe?g|png|webp)", url, re.I)))):
            return url
    texte = "".join(e.text or "" for e in item if e.tag.split("}")[-1] in ("description", "encoded"))
    trouve = re.search(r'<img[^>]+src=["\'](https://[^"\']+)', texte)
    return html.unescape(trouve.group(1)) if trouve else ""

listes = []
for rubrique, source, url in FLUX:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 DropDuJour"})
        racine = ET.fromstring(urllib.request.urlopen(req, timeout=20).read())
        items = [{"rubrique": rubrique, "source": source,
                  "titre": (i.findtext("title") or "").strip(),
                  "lien": (i.findtext("link") or "").strip(),
                  "image": image(i)}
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
