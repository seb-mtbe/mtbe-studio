#!/usr/bin/env python3
"""Retire d'Instagram / Facebook les publications listées dans retraits.json (demande de seb uniquement : c'est définitif).
Essai à blanc par défaut. Ne supprime que si le texte en ligne commence bien comme prévu. Garde une trace dans retires.json."""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
from meta import API, decouvrir, get

def erreur(e):
    try: return json.load(e).get("error", {}).get("message", "")[:200]
    except Exception: return f"HTTP {e.code}"

def main():
    dry, tok = os.environ.get("DRY_RUN", "1") != "0", os.environ["META_ACCESS_TOKEN"]
    _, ptok, _ = decouvrir()
    droits = [p["permission"] for p in get("me/permissions", access_token=tok).get("data", []) if p.get("status") == "granted"]
    print("droits de la clé :", ", ".join(sorted(droits)))
    try: faits = json.load(open("retires.json", encoding="utf-8"))
    except FileNotFoundError: faits = []
    chiffres = {v["id"]: v for n in json.load(open("stats.json", encoding="utf-8"))["reseaux"].values() for v in n.get("videos", [])}
    rate = 0
    for x in json.load(open("retraits.json", encoding="utf-8")):
        if any(f["id"] == x["id"] for f in faits): continue
        champ, t = ("caption", tok) if x["reseau"] == "instagram" else ("description", ptok)
        nom = f"{x['reseau']} · {x['debut']}"
        try:
            texte = get(x["id"], fields=champ, access_token=t).get(champ) or ""
            if not texte.startswith(x["debut"]): print("REFUS, le texte ne correspond pas :", nom); rate += 1; continue
            if dry: print("[ESSAI] serait retiré :", nom); continue
            req = urllib.request.Request(f"{API}/{x['id']}?{urllib.parse.urlencode({'access_token': t})}", method="DELETE")
            with urllib.request.urlopen(req, timeout=60) as r: rep = json.load(r)
            if not rep.get("success"): print("ÉCHEC :", nom, rep); rate += 1; continue
            faits.append({**x, "date": time.strftime("%Y-%m-%d"), "texte": texte, "chiffres": chiffres.get(x["id"])}); print("retiré :", nom)
        except urllib.error.HTTPError as e: print("ÉCHEC :", nom, erreur(e)); rate += 1
    if not dry: json.dump(faits, open("retires.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if rate: sys.exit(f"{rate} publication(s) non retirée(s).")

if __name__ == "__main__": main()
