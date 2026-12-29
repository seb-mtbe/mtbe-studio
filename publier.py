#!/usr/bin/env python3
"""Publie une vidéo de data.json sur Instagram (Reel) ou Facebook (vidéo de Page).
Usage : publier.py ID-RESEAU (ex. v1-instagram). DRY_RUN=1 : essai à blanc."""
import json, os, sys, time, urllib.parse, urllib.request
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
    cap, url = v["legendes"].get(net), SITE + v["video"]
    if not cap: sys.exit("réseau inconnu (TikTok se publie à la main)")
    print(f"[{'ESSAI' if dry else 'RÉEL'}] {net} · {url}\n{cap}")
    if dry: return
    if net == "instagram":
        tok, ig = os.environ["META_ACCESS_TOKEN"], os.environ["IG_USER_ID"]
        c = post(f"{ig}/media", {"media_type": "REELS", "video_url": url, "caption": cap, "access_token": tok})["id"]
        for _ in range(60):
            st = get(c, {"fields": "status_code", "access_token": tok})["status_code"]
            if st == "FINISHED": break
            if st in ("ERROR", "EXPIRED"): sys.exit(f"échec Instagram : {st}")
            time.sleep(10)
        else: sys.exit("délai dépassé")
        print("publié :", post(f"{ig}/media_publish", {"creation_id": c, "access_token": tok}))
    elif net == "facebook":
        page, tok = os.environ["FB_PAGE_ID"], os.environ["FB_PAGE_TOKEN"]
        print("publié :", post(f"{page}/videos", {"file_url": url, "description": cap, "access_token": tok}))
    else:
        sys.exit("TikTok se publie à la main")
    v.setdefault("publie", {})[net] = time.strftime("%Y-%m-%d")
    json.dump(d, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

main()
