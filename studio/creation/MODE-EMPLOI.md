# Créer un rendu à valider
Depuis la racine du dépôt, sur ta branche de travail remise à jour (`git fetch origin main && git checkout -f -B TA-BRANCHE origin/main`) :
1. Écris `/tmp/demande.json` (exemples plus bas), puis `python3 studio/creation/creer.py /tmp/demande.json`.
2. REGARDE `/tmp/controle.jpg` : texte lisible, rien de coupé, sens juste, charte respectée. Sinon corrige et relance (remets d'abord le dépôt à jour).
3. `python3 studio/creation/deposer.py ID /tmp/commit.txt /tmp/corps.md` met en ligne et affiche le marqueur à placer dans la réponse du tchat.
Correction d'un rendu existant : même chose avec `"id": "v5"` dans la demande. Le statut repasse toujours à « à valider ».

## Formats
- `image` : publication 1080×1350, Instagram et Facebook. `story` : image 1080×1920, Instagram seulement, sans sondage ni lien cliquable (impossibles automatiquement). `video` : Reel 1080×1920 de 3 à 60 s, Instagram et Facebook, plus TikTok préparé.
- `heure` et `date` : heure de Paris, dans le futur. Chaque réseau part à son heure de pointe (`pointes` et `pointes_weekend` dans data.json), ajoutée toute seule ; `"heures":{"tiktok":"12:00"}` la change pour un réseau, `"heure_unique":true` garde `heure` partout.
- `fond` (facultatif) : photo. Sans fond, courbes de niveau MTBE.
- `"ia": true` si un visuel est généré par IA ; écris alors « Visuel généré par IA » dans chaque légende.

```json
{"format":"image","titre":"Ta suspension est réglée… à l'aveugle ?","date":"2026-12-30","heure":"18:30",
 "surtitre":"Suspension","texte":"Ta suspension est réglée…","accent":"à l'aveugle ?","sous":"Dis-nous en commentaire comment tu fais.",
 "legendes":{"instagram":"…","facebook":"…"}}
```
```json
{"format":"video","titre":"…","date":"2026-12-30","heure":"18:30",
 "scenes":[{"duree":2,"texte":"Accroche","accent":"en bronze ?"},
  {"duree":3,"texte":"Pars des","accent":"bonnes valeurs.","sous":"Une phrase courte.","capture":"studio/captures/sag3.png"}],
 "legendes":{"instagram":"…","facebook":"…","tiktok":"…"}}
```
Vidéo avec les images de seb : `"video_fond":"/chemin/video.mp4"`, `"debut":4` (secondes), `"son":true` pour garder le son. La fin MTBE (logo, inscription) s'ajoute seule ; `"fin":false` la retire. Captures réelles disponibles : `studio/captures/` (regarde-les avant de les choisir, elles contiennent des données de démonstration : dis-le dans la légende).

## Mettre à jour les rapports
`python3 studio/creation/analyser.py /tmp/demande.json /tmp/commit.txt /tmp/corps.md` enregistre ton analyse et les chiffres TikTok dans l'onglet Stats (format en tête du fichier).

## TikTok, avec les outils Metricool
Chiffres : `getBrandSettings` donne l'identifiant de la marque, puis `getAnalyticsDataByMetrics` avec TKPO02 (date, en heure UTC), TKPO05 (texte), TKPO07 (vues), TKPO08 (j'aime), TKPO09 (commentaires), TKPO10 (partages), TKPO15 (durée regardée), et dans un second appel TKEV07 (abonnés). Enregistre-les avec `analyser.py`. Une valeur vide n'est pas un zéro. Pour une vidéo déjà présente, garde le même début de titre et la même date : elle est mise à jour, pas doublée.

Programmer, quand un message contient `<!-- tiktok:ID:FICHIER -->` :
1. `python3 studio/creation/tiktok.py verifier ID FICHIER`. REFUS : ne programme rien, explique à seb en une phrase.
2. Regarde avec `getScheduledPosts` si cette vidéo y est déjà. Un brouillon (même uuid, ou même texte) se complète avec `updateScheduledPost` et `draft: false`. Rien : `createScheduledPost`. Jamais deux fois la même vidéo.
3. Un seul réseau, `tiktok` : Instagram et Facebook partent déjà par l'appli. `media` = l'adresse donnée, `text` = le texte donné, `autoPublish: true`, heure de Paris, `tiktokData` : `privacyOption: PUBLIC_TO_EVERYONE`, `commercialContentOwnBrand: true`, `title` = le titre, `isAigc` = la valeur `ia` (vraie aussi pour une voix de synthèse). Une image donne aussi un fichier public.
4. `tiktok.py noter ID programmé UUID - /tmp/commit.txt /tmp/corps.md`, puis confirme à seb en une phrase. Si Metricool refuse : note `échec`, donne la raison simplement, n'essaie pas une autre voie.
Annuler (`verifier` répond ANNULER) : `updateScheduledPost` avec `draft: true` (aucune suppression possible), puis note `annulé`. Si c'est déjà publié, dis-le et note `publié`.
Quand l'heure est passée, `getScheduledPosts` donne PUBLISHED et l'adresse : note `publié` avec l'adresse.
Ne touche jamais aux autres publications de Metricool, que seb a programmées lui-même. La formule sans frais limite le nombre de publications par mois (environ 20, chaque réseau compte à part) : si Metricool parle de limite ou de paiement, arrête-toi et dis-le à seb.

## Mettre en place le planning validé
Quand un message contient `<!-- planning:ID -->`, seb a validé les vidéos prêtes du planning affiché dans « À valider » (planning.json) :
1. `python3 studio/creation/planning.py verifier ID`. REFUS : ne modifie rien, explique-le en une phrase.
2. Pour chaque ligne Metricool donnée (vidéos du 2 au 8 janvier, refaites sur le modèle) : retrouve la publication par son uuid avec `getScheduledPosts`, puis `updateScheduledPost` en gardant tous ses champs, sauf `text`, `media` et la date donnés, et avec `draft: false` (elles sont en brouillon depuis le 1er janvier : l'ancien style ne doit plus partir). Cet accord est la seule exception à la règle « ne touche pas aux publications que seb a programmées ». Rien d'autre ne change.
3. Pour chaque ligne « TIKTOK à programmer » : suis la section TikTok. Si Metricool annonce une limite, arrête-toi, note les vidéos programmées et dis à seb lesquelles restent.
4. Relis `getScheduledPosts` pour contrôler textes, vidéos et dates, puis `planning.py noter ID /tmp/commit.txt /tmp/corps.md` et confirme à seb en deux phrases. Si une seule modification échoue, ne note rien et dis précisément laquelle.
seb demande un changement du planning : modifie planning.json sous un NOUVEL `id` (le planning repasse alors à valider), jamais sous le même.

## Retirer une publication déjà en ligne

Seulement si seb le demande : c'est définitif. Liste dans `retraits.json` (réseau, identifiant de `stats.json`, début du texte, raison), fusionne, puis lance `retirer.yml` à blanc (`essai_a_blanc=true`), lis le résultat, et seulement ensuite pour de vrai. La trace et les derniers chiffres restent dans `retires.json`. TikTok : aucun outil ne le permet, seb le fait dans l'appli TikTok.

## Compte perso « Roue Carrée » (seb, 01/01/2027) : séparation stricte
- Deux comptes : `mtbe` (par défaut : MTB Explorer, @mtbexplorer.fr, TikTok @mtb.explorer.fr) et `roue-carree` (perso de seb : Instagram @roue.carree, TikTok @mtb.roue.carree). Champ `compte` de chaque publication dans data.json ; le filtre « Roue Carrée » de l'appli n'affiche que le perso.
- Une vidéo du projet « compte perso roue caree » arrive par `python3 studio/creation/externe.py demande.json commit.txt corps.md` (format en tête du fichier ; `--essai` pour tester sans rien mettre en ligne). Elle est déposée « à valider » sous le compte perso, jamais publiée sans le bouton de seb. Refusé : autre compte, mention de MTB Explorer ou du lien Tally dans la légende, Reel qui n'est pas 1080×1920 de 3 à 90 s.
- Publication : Instagram seulement, par l'appli, avec la clé `RC_META_ACCESS_TOKEN` (saisie par seb dans les secrets GitHub, jamais dans le chat). Le code vérifie que le compte Instagram trouvé est bien @roue.carree (et @mtbexplorer.fr pour l'autre) : sinon rien ne part. TikTok et Facebook perso : à la main (la formule sans frais de Metricool n'accepte qu'UNE marque, celle de MTB Explorer) ; `tiktok.py` refuse tout ce qui n'est pas MTB Explorer.
- Ton de l'agent pour le perso : voix de seb, simple, sans slogan MTB Explorer, sans lien bêta, sans rapports de croissance.
- Pas encore de relevé de statistiques pour le perso (à ajouter une fois la clé en place).
