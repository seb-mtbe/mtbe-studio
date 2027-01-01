"""Aide commune : à partir du jeton d'un COMPTE, retrouve la Page Facebook, son jeton et le compte Instagram.
Deux comptes sont séparés : « mtbe » (MTB Explorer, @mtbexplorer.fr) et « roue-carree » (perso de seb, @roue.carree).
Chaque compte a SON jeton ; on ne passe jamais de l'un à l'autre, et le compte Instagram trouvé doit porter le bon nom."""
import json, os, urllib.parse, urllib.request
API = "https://graph.facebook.com/v25.0"
COMPTES = {
    "mtbe": {"nom": "MTB Explorer", "ig": "mtbexplorer.fr", "tiktok": "mtb.explorer.fr", "pref": "", "reseaux": ("instagram", "facebook")},
    "roue-carree": {"nom": "Roue Carrée (perso)", "ig": "roue.carree", "tiktok": "mtb.roue.carree", "pref": "RC_", "reseaux": ("instagram",)},
}

def compte_de(v):
    """Compte d'une publication ; sans mention = MTB Explorer (anciennes publications). Un compte inconnu arrête tout."""
    c = v.get("compte") or "mtbe"
    if c not in COMPTES: raise SystemExit(f"Compte « {c} » inconnu : rien n'est publié.")
    return c

def jeton(compte):
    """Jeton Meta du compte (secret GitHub META_ACCESS_TOKEN ou RC_META_ACCESS_TOKEN), sinon None."""
    return os.environ.get(COMPTES[compte]["pref"] + "META_ACCESS_TOKEN") or None

def get(path, **p):
    with urllib.request.urlopen(f"{API}/{path}?{urllib.parse.urlencode(p)}", timeout=60) as r:
        return json.load(r)

def decouvrir(compte="mtbe"):
    """Renvoie (page_id, page_token, ig_id) du compte demandé. Les secrets PAGE/IG facultatifs (préfixés RC_ pour Roue Carrée) priment."""
    c, pref = COMPTES[compte], COMPTES[compte]["pref"]
    tok = jeton(compte)
    if not tok: raise SystemExit(f"Jeton Meta de « {c['nom']} » absent : rien n'est publié.")
    page, ptok, ig = (os.environ.get(pref + k) for k in ("FB_PAGE_ID", "FB_PAGE_TOKEN", "IG_USER_ID"))
    if not (page and ptok and ig):
        d = get("me/accounts", fields="id,name,access_token,instagram_business_account{id,username}", access_token=tok).get("data", [])
        avec = [x for x in d if "instagram_business_account" in x]
        p = next((x for x in avec if x["instagram_business_account"].get("username") == c["ig"]), None)  # le bon compte, pas « le premier »
        if not p and compte == "mtbe" and avec and not any(x["instagram_business_account"].get("username") for x in avec): p = avec[0]  # ancien repli, seulement si les noms sont illisibles
        if not p: raise SystemExit(f"Aucune Page avec le compte Instagram @{c['ig']} accessible avec ce jeton.")
        page = page or p["id"]; ptok = ptok or p["access_token"]; ig = ig or p["instagram_business_account"]["id"]
    verifier(compte, ig, tok)
    return page, ptok, ig

def verifier(compte, ig, tok):
    """Dernier garde-fou : le compte Instagram visé porte bien le nom attendu (jamais le perso sous MTB Explorer, ni l'inverse)."""
    attendu = COMPTES[compte]["ig"]
    try: nom = get(ig, fields="username", access_token=tok).get("username")
    except Exception as e:
        if compte == "mtbe": return  # comportement d'origine conservé pour MTB Explorer
        raise SystemExit(f"Impossible de vérifier que {ig} est @{attendu} : rien n'est publié. ({e})")
    if nom and nom != attendu: raise SystemExit(f"Le compte Instagram trouvé est @{nom} et non @{attendu} : rien n'est publié.")
    if not nom and compte != "mtbe": raise SystemExit(f"Nom du compte Instagram illisible : rien n'est publié.")
