#!/usr/bin/env python3
"""Relève chaque jour les statistiques et les commentaires Instagram / Facebook (API officielle Meta).
Chaque appel est isolé : une erreur est notée dans le journal, sans bloquer le reste."""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
from meta import decouvrir
API = "https://graph.facebook.com/v25.0"
today = time.strftime("%Y-%m-%d")
S = json.load(open("stats.json", encoding="utf-8"))
C = {"maj": today, "commentaires": []}
log = []

def get(path, **p):
    try:
        with urllib.request.urlopen(f"{API}/{path}?{urllib.parse.urlencode(p)}", timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try: msg = json.load(e).get("error", {}).get("message", "")[:160]
        except Exception: msg = ""
        log.append(f"{path.split('/')[-1][:12]} {p.get('metric', '')} : HTTP {e.code} {msg}"); return None
    except Exception as e:
        log.append(f"{path.split('/')[-1][:12]} : {e}"); return None

def point(net, val):
    pts = S["reseaux"][net]["abonnes"]
    if val is not None and (not pts or pts[-1]["date"] != today):
        pts.append({"date": today, "valeur": val})

tok = os.environ.get("META_ACCESS_TOKEN")
if tok:
    page, ptok, ig = decouvrir()
if not tok:
    print("Clé Meta absente : rien à relever (normal avant la configuration)."); sys.exit(0)

a = get(ig, fields="followers_count", access_token=tok)
if a: point("instagram", a.get("followers_count"))
vids = []
m = get(f"{ig}/media", fields="id,caption,timestamp,media_type,like_count,comments_count", limit=25, access_token=tok)
for x in (m or {}).get("data", []):
    v = {"id": x["id"], "titre": (x.get("caption") or "")[:60], "date": x["timestamp"][:10],
         "likes": x.get("like_count"), "commentaires": x.get("comments_count")}
    ins = get(f"{x['id']}/insights", metric="views,reach,shares,saved,ig_reels_avg_watch_time", access_token=tok)
    for i in (ins or {}).get("data", []):
        val = (i.get("values") or [{}])[0].get("value", i.get("total_value", {}).get("value"))
        v[{"views": "vues", "reach": "portee", "shares": "partages", "saved": "enregistrements",
           "ig_reels_avg_watch_time": "duree_moy_ms"}.get(i["name"], i["name"])] = val
    vids.append(v)
    cm = get(f"{x['id']}/comments", fields="id,text,username,timestamp", limit=50, access_token=tok)
    for c in (cm or {}).get("data", []):
        C["commentaires"].append({"reseau": "instagram", "media": x["id"], "id": c["id"], "auteur": c.get("username"),
                                  "texte": c.get("text"), "date": (c.get("timestamp") or "")[:10]})
if vids: S["reseaux"]["instagram"]["videos"] = vids

if page and ptok:
    f = get(page, fields="followers_count,fan_count", access_token=ptok)
    if f: point("facebook", f.get("followers_count", f.get("fan_count")))
    fv = get(f"{page}/videos", fields="id,description,created_time,likes.summary(true),comments.summary(true)", limit=25, access_token=ptok)
    out = []
    for x in (fv or {}).get("data", []):
        v = {"id": x["id"], "titre": (x.get("description") or "")[:60], "date": x["created_time"][:10],
             "likes": x.get("likes", {}).get("summary", {}).get("total_count"),
             "commentaires": x.get("comments", {}).get("summary", {}).get("total_count")}
        names = {"total_video_views": "vues", "total_video_impressions_unique": "portee",
                 "total_video_avg_time_watched": "duree_moy_ms", "total_video_reactions_by_type_total": None}
        for m, k in names.items():
            if not k: continue
            ins = get(f"{x['id']}/video_insights", metric=m, access_token=ptok)
            vals = [(i.get("values") or [{}])[0].get("value") for i in (ins or {}).get("data", [])]
            if vals and vals[0] is not None: v[k] = vals[0]
            else: log.append(f"facebook {x['id'][-6:]} {m} : aucune valeur")
        out.append(v)
    if out: S["reseaux"]["facebook"]["videos"] = out

S["maj"] = today
json.dump(S, open("stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(C, open("comments.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("relevé terminé ;", len(log), "avertissement(s)"); [print(" -", l) for l in log]
