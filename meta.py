"""Aide commune : à partir du seul jeton Meta, retrouve la Page Facebook, son jeton et le compte Instagram."""
import json, os, urllib.parse, urllib.request
API = "https://graph.facebook.com/v25.0"

def get(path, **p):
    with urllib.request.urlopen(f"{API}/{path}?{urllib.parse.urlencode(p)}", timeout=60) as r:
        return json.load(r)

def decouvrir():
    """Renvoie (page_id, page_token, ig_id). Les secrets PAGE/IG facultatifs priment s'ils existent."""
    tok = os.environ["META_ACCESS_TOKEN"]
    page, ptok, ig = os.environ.get("FB_PAGE_ID"), os.environ.get("FB_PAGE_TOKEN"), os.environ.get("IG_USER_ID")
    if not (page and ptok and ig):
        d = get("me/accounts", fields="id,name,access_token,instagram_business_account", access_token=tok).get("data", [])
        p = next((x for x in d if "instagram_business_account" in x), d[0] if d else None)
        if not p: raise SystemExit("Aucune Page accessible avec ce jeton : vérifier les actifs de l'utilisateur système.")
        page = page or p["id"]; ptok = ptok or p["access_token"]
        ig = ig or p.get("instagram_business_account", {}).get("id")
        if not ig: raise SystemExit("Aucun compte Instagram professionnel relié à la Page.")
    return page, ptok, ig
