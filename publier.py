#!/usr/bin/env python3
"""Publie un élément de data.json : vidéo (Reel Instagram, vidéo de Page Facebook), image ou story (Instagram).
Usage : publier.py ID-RESEAU (ex. v1-instagram). DRY_RUN=1 : essai à blanc."""
import json, os, sys, time, urllib.parse, urllib.request
from meta import decouvrir, compte_de, jeton, COMPTES
API = "https://graph.facebook.com/v25.0"
SITE = "https://seb-mtbe.github.io/mtbe-studio/"

def post(path, data):
    req = urllib.request.Request(f"{API}/{path}", urllib.parse.urlencode(data).encode())
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)

def get(path, params):
    with urllib.request.urlopen(f"{API}/{path}?{urllib.parse.urlencode(params)}", timeout=60) as r:
        return json.load(r)

def main():
    d = json.load(open("data.json", encoding="utf-8"))
    if d.get("pause") or os.path.exists("PAUSE"):
        sys.exit("En pause : rien n'est publié.")
    vid, _, net = sys.argv[1].partition("-")
    dry = os.environ.get("DRY_RUN", "1") != "0"
    v = next((x for x in d["videos"] if x["id"] == vid), None)
    if not v: sys.exit(f"vidéo {vid} introuvable")
    if v["statut"] not in ("validé", "publié"): sys.exit(f"statut « {v['statut']} » : validation de seb requise.")
    if net in v.get("publie", {}): sys.exit(f"{net} déjà publié le {v['publie'][net]}.")
    cpt = compte_de(v)
    if net not in COMPTES[cpt]["reseaux"]: sys.exit(f"{net} : pas prévu pour le compte « {COMPTES[cpt]['nom']} » (TikTok et Facebook de ce compte : à la main).")
    img, story = v.get("image"), v.get("format") == "story"
    cap, url = v["legendes"].get(net), SITE + (img or v["video"])
    if net not in ("instagram", "facebook") or cap is None or (not cap and not story): sys.exit("réseau non prévu pour cet élément (TikTok se publie à la main)")
    if story and net != "instagram": sys.exit("les stories ne partent que sur Instagram")
    print(f"[{'ESSAI' if dry else 'RÉEL'}] {COMPTES[cpt]['nom']} · {net} · {url}\n{cap}")
    if dry: return
    for _ in range(20):  # le fichier doit être en ligne avant que Meta vienne le chercher
        try:
            urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=20).close(); break
        except OSError: time.sleep(15)
    else: sys.exit("fichier pas encore en ligne")
    if net == "instagram":
        _, _, ig = decouvrir(cpt); tok = jeton(cpt)
        c = post(f"{ig}/media", {**({"media_type": "STORIES", "image_url": url} if story else {"image_url": url, "caption": cap} if img
            else {"media_type": "REELS", "video_url": url, "caption": cap}), "access_token": tok})["id"]
        for _ in range(60):
            st = get(c, {"fields": "status_code", "access_token": tok})["status_code"]
            if st == "FINISHED": break
            if st in ("ERROR", "EXPIRED"): sys.exit(f"échec Instagram : {st}")
            time.sleep(10)
        else: sys.exit("délai dépassé")
        print("publié :", post(f"{ig}/media_publish", {"creation_id": c, "access_token": tok}))
    elif net == "facebook":
        page, tok, _ = decouvrir(cpt)
        print("publié :", post(f"{page}/photos", {"url": url, "caption": cap, "access_token": tok}) if img
              else post(f"{page}/videos", {"file_url": url, "description": cap, "access_token": tok}))
    else:
        sys.exit("TikTok se publie à la main")
    v.setdefault("publie", {})[net] = time.strftime("%Y-%m-%d")
    json.dump(d, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

main()
