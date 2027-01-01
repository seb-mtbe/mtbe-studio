#!/usr/bin/env python3
"""Relève chaque jour les statistiques et les commentaires Instagram / Facebook (API officielle Meta).
Chaque appel est isolé : une erreur est notée dans le journal, sans bloquer le reste."""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from meta import decouvrir
API = "https://graph.facebook.com/v25.0"
PARIS = ZoneInfo("Europe/Paris")
today = datetime.now(PARIS).strftime("%Y-%m-%d")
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

def quand(ts):
    """Date et heure de Paris d'un horodatage Meta (2026-12-29T18:00:12+0000)."""
    d = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z").astimezone(PARIS)
    return {"date": d.strftime("%Y-%m-%d"), "heure": d.strftime("%H:%M")}

def valeurs(rep):
    """Chiffres d'une réponse « insights », par nom de mesure."""
    out = {}
    for i in (rep or {}).get("data", []):
        v = i.get("total_value", {}).get("value")
        if v is None: v = (i.get("values") or [{}])[-1].get("value")
        if isinstance(v, dict): v = sum(x for x in v.values() if isinstance(x, (int, float)))
        if v is not None: out[i["name"]] = v
    return out

def jours(net, lire, recul=30):
    """Complète l'historique quotidien : jours manquants, plus les 2 derniers jours (encore provisoires)."""
    R = S["reseaux"][net]; deja = {j["date"]: j for j in R.get("jours", [])}; vides = 0
    for k in range(1, recul + 1):
        deb = datetime.now(PARIS).replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=k)
        cle = deb.strftime("%Y-%m-%d")
        if cle in deja and k > 2: continue
        v = lire(deb, deb + timedelta(days=1))
        if v: deja[cle] = {"date": cle, **v}; vides = 0
        else:
            vides += 1
            if vides >= 3: break
    if deja: R["jours"] = [deja[c] for c in sorted(deja)][-400:]

tok = os.environ.get("META_ACCESS_TOKEN")
if tok:
    page, ptok, ig = decouvrir()
if not tok:
    print("Clé Meta absente : rien à relever (normal avant la configuration)."); sys.exit(0)

a = get(ig, fields="followers_count", access_token=tok)
if a: point("instagram", a.get("followers_count"))
vids = []
m = get(f"{ig}/media", fields="id,caption,timestamp,media_type,media_product_type,like_count,comments_count", limit=25, access_token=tok)
for x in (m or {}).get("data", []):
    v = {"id": x["id"], "titre": (x.get("caption") or "")[:60], **quand(x["timestamp"]),
         "format": "Reel" if x.get("media_product_type") == "REELS" else {"VIDEO": "Vidéo", "CAROUSEL_ALBUM": "Carrousel"}.get(x.get("media_type"), "Image"),
         "likes": x.get("like_count"), "commentaires": x.get("comments_count")}
    ins = get(f"{x['id']}/insights", metric="views,reach,shares,saved" + (",ig_reels_avg_watch_time" if v["format"] == "Reel" else ""), access_token=tok)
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
IGJ = {"views": "vues", "reach": "portee", "total_interactions": "interactions", "profile_views": "visites", "website_clicks": "clics"}
jours("instagram", lambda a, b: {IGJ[k]: v for k, v in valeurs(get(f"{ig}/insights", metric=",".join(IGJ), period="day",
      metric_type="total_value", since=int(a.timestamp()), until=int(b.timestamp()), access_token=tok)).items() if k in IGJ})

if page and ptok:
    f = get(page, fields="followers_count,fan_count", access_token=ptok)
    if f: point("facebook", f.get("followers_count", f.get("fan_count")))
    out = []
    nb = lambda x, c: x.get(c, {}).get("summary", {}).get("total_count")
    f = get(f"{page}/videos", fields="id,description,created_time,views,likes.summary(true),comments.summary(true)", limit=25, access_token=ptok)
    for x in (f or {}).get("data", []):
        v = {"id": x["id"], "titre": (x.get("description") or "")[:60], **quand(x["created_time"]), "format": "Reel",
             "likes": nb(x, "likes"), "commentaires": nb(x, "comments"), "vues": x.get("views")}
        vieux = v["date"] < (datetime.now(PARIS) - timedelta(days=2)).strftime("%Y-%m-%d")
        if vieux and not (v["vues"] or v["likes"] or v["commentaires"]): continue  # jamais diffusée : doublon ou brouillon
        d = valeurs(get(f"{x['id']}/video_insights", metric="post_video_avg_time_watched", access_token=ptok)).get("post_video_avg_time_watched")
        if d: v["duree_moy_ms"] = d
        out.append(v)
    f = get(f"{page}/photos", type="uploaded", fields="id,name,created_time,page_story_id,album{type},likes.summary(true),comments.summary(true)", limit=25, access_token=ptok)
    for x in (f or {}).get("data", []):
        if x.get("album", {}).get("type") in ("profile", "cover") or not x.get("page_story_id"): continue
        ins = valeurs(get(f"{x['page_story_id']}/insights", metric="post_media_view", access_token=ptok))
        out.append({"id": x["id"], "titre": (x.get("name") or "")[:60], **quand(x["created_time"]), "format": "Image",
                    "likes": nb(x, "likes"), "commentaires": nb(x, "comments"), "vues": ins.get("post_media_view")})
    if out: S["reseaux"]["facebook"]["videos"] = out
    FBJ = {"page_media_view": "vues", "page_post_engagements": "interactions", "page_views_total": "visites"}
    jours("facebook", lambda a, b: {FBJ[k]: v for m in FBJ for k, v in valeurs(get(f"{page}/insights/{m}", period="day",
          since=int(a.timestamp()), until=int(b.timestamp()), access_token=ptok)).items() if k in FBJ}, 10)

S["maj"] = today
json.dump(S, open("stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(C, open("comments.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("relevé terminé ;", len(log), "avertissement(s)"); [print(" -", l) for l in log]
