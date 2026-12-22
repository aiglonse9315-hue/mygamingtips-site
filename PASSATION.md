# PASSATION — Site MyGamingTips

> **À lire en premier dans toute nouvelle conversation (ZCode, Claude Code…) sur ce projet.**
> **À mettre à jour à CHAQUE modification du projet** (règle fixée par l'utilisateur le 2026-09-12) : renseigner « Dernières modifications connues », ajuster l'arborescence et les problèmes ouverts si impactés.
> Rédigé le 2026-09-12 après l'erreur 413 qui a clôturé la conversation précédente.

## Contexte du projet

Site vitrine statique (HTML/CSS/JS, aucun framework) promouvant :
- **l'application mobile MyGamingTips** — astuces, guides et tips triés/ vérifiés sur les jeux populaires, gestion de favoris et de playlists multi-sessions ;
- **le compagnon Windows associé** — killer feature : lecteur vidéo overlay **sans pub pendant qu'on joue**.

- **Design retenu** : *Dark Néon Gaming* (option A) — sombre, néons violet/cyan, glow, glassmorphism, aligné sur le DESIGN.md de l'app (« Arcade Vivante »).
- **Structure retenue** : *One-Page Interactif Démo* (modèle C) — démos live inline (toggle jour/nuit réel sur le hero, sélecteur de langue qui traduit instantanément, mockup overlay vidéo).
- **i18n** : 12 langues (`locales/*.json` : ar, de, en, es, fr, hi, it, ja, ko, pt, ru, zh) avec détection auto, switch, RTL arabe.
- **Protections** : anti-clic droit (`js/protections.js`).
- **Déploiement** : Cloudflare Pages → **https://mygamingtips-site.pages.dev** (vérifier avec Ctrl+Shift+R).

## Arborescence

| Dossier / fichier | Rôle |
|---|---|
| `index.html` | Page unique (sections : Hero, Features, Mobile, Windows, Communauté, Plus, Download) |
| `desktop-version.json` | avis de nouvelle version lu par l'application Windows (≥ 1.5.0), une fois par jour : `{"version":"1.5.3","url":"https://mygamingtips-site.pages.dev/"}` (voir session du 2026-12-22) |
| `css/` | tokens, reset, base, components, gaming-background, promo · `variante-a/b/c.css` = les 3 habillages à l'essai (voir session du 2026-11-19) |
| `js/` | main, i18n, mobile-i18n, windows-i18n, theme, promo, protections, performance · `variantes.js` = barre de comparaison des variantes |
| `.claude/` | outils locaux **gitignorés, jamais déployés** : serveur de prévisualisation, captures et contrat automatique (voir session du 2026-11-19) |
| `locales/` | 12 fichiers de traduction JSON |
| `assets/` | images utilisées par le site (screenshots, logo, brand, icons) |
| `imageapp/` | captures source de l'app fournies par l'utilisateur |
| `miniatures/` | ⭐ versions allégées de TOUTES les images (voir ci-dessous) |
| `generer_miniatures.py` | script de régénération des miniatures |
| `compresser_images_web.py` | script de génération des WebP servies par le site (voir ci-dessous) |
| `Conversationini.txt` | transcription de la conversation initiale de création du site |

Références externes : DESIGN.md et PRODUCT.md de l'app sont dans le projet applicatif `D:\NONO Projet APP\Zprojet\MygamingTis` (**chemin introuvable le 2026-11-19** : le projet a dû être déplacé ; les règles du DESIGN.md utiles au site sont recopiées dans `css/tokens.css` et les briefs de `docs/`).

## ⚠️ L'incident 413 (à ne pas reproduire)

La conversation précédente est morte sur : `status=413 — Request body too large. Maximum size is 52428800 bytes` (50 Mo).

**Cause** : ZCode renvoie tout l'historique à chaque requête. Les images lues en conversation sont encodées en base64 (+33 %). Le projet contient 338 images totalisant 325 Mo (203 font plus de 1 Mo). Lire ne serait-ce que 25-30 captures originales (≈ 1,4-1,9 Mo chacune) fait dépasser les 50 Mo → la conversation est **perdue sans récupération** (retryable=false, et même `/compact` échoue car il requiert l'historique complet).

**Règles pour les conversations futures** :
1. **Ne jamais lire les images de `imageapp/` ni d'`assets/` directement** — toujours leurs équivalents dans `miniatures/`.
2. Lire les miniatures **par petites séries** (3-4 à la fois, 10 max par conversation).
3. **Ne jamais lire `Conversationini.txt` en entier** (200 Ko ≈ 60 k tokens). Le présent fichier le résume ; si un détail manque, faire des recherches ciblées (`grep`) dans le fichier plutôt qu'une lecture complète.
4. Éviter de dumper de grosses sorties de commandes en continu.

## 📁 Le dossier `miniatures/`

Miroir exact de `imageapp/` et `assets/` (mêmes sous-dossiers, mêmes noms de fichiers ; PNG sans transparence réelle convertis en `.jpg`).

- Largeur max 800 px, JPEG qualité 82 (ou PNG si transparence réelle : logos).
- **338 images : 325 Mo → 31,8 Mo (10 %)** — moyenne ≈ 94 Ko, aucune > 400 Ko.
- En base64, une miniature pèse ≈ 125 Ko → on peut en montrer ~20-30 par conversation sans danger (en restant prudent car l'historique texte s'ajoute).

**Après ajout de nouvelles images** dans `imageapp/` ou `assets/`, relancer :
```
python generer_miniatures.py
```
(le script régénère tout `miniatures/` — rapide, ~30 s).

## Dernières modifications connues (session du 2026-12-22 — Claude Code, installateur Windows 1.5.3)

**Demande du client** : « met a jours la version sur le site pour le lien du téléchargement ».
- **Release GitHub `v1.5.3`** créée sur `aiglonse9315-hue/mygamingtips-site`, marquée « Latest », avec `MyGamingTips-Setup-1.5.3.exe` : copie de `D:\NONO\Projetapps\Zproject\mydesktopTip\dist\MyGamingTips Setup 1.5.3.exe`, 126 706 129 octets, sha256 `7DB0073AFF300224DE12A2A81B6F9B245A5B05C6529C9708C340381D11850795` (identique à l'empreinte relevée par GitHub). Les releases `v1.4.2` et `v1.5.0` restent en place.
- **`index.html`** : les deux liens « Télécharger pour Windows » (bouton du haut, carte de la section Download) pointent sur `releases/download/v1.5.3/MyGamingTips-Setup-1.5.3.exe`. Aucun autre fichier du site (`locales/`, `js/`) ne cite de numéro de version.
- **`desktop-version.json`** (nouveau, à la racine) : `{"version":"1.5.3","url":"https://mygamingtips-site.pages.dev/"}`. L'application Windows ≥ 1.5.0 le lit une fois par jour, à l'adresse `https://mygamingtips-site.pages.dev/desktop-version.json`, écrite dans chaque version installée. Si `version` est plus grand que le sien, elle affiche « Nouvelle version … disponible. Télécharger », qui ouvre `url` dans le navigateur. Les règles de ce fichier :
  - `version` : trois nombres ;
  - `url` : une page de ce même site, sinon l'application ouvre l'accueil ;
  - aucune redirection : elle n'en suit pas ;
  - 2 048 octets au plus ;
  - UTF-8.
  **À chaque nouvelle version : créer la release, changer les deux liens, PUIS ce fichier.** Les installations 1.4.2 ne lisent pas ce fichier.
- Le fichier existe vraiment : la règle `/* /index.html 200` de `_redirects` ne s'applique qu'aux adresses sans fichier. Avant ce commit, cette adresse rendait la page d'accueil.

## Modifications de la session du 2026-12-20 (Claude Code, version A+)

**🚀 Mise en ligne du 2026-12-20 (demande du client : « mets cette version en ligne à la place de l'ancienne et mets à jour l'installateur Windows 1.5.0 »)** :
- **A+ est désormais LE site** : `index.html` porte `<html lang="fr" id="variante-a" data-pixel="hd">` et charge `css/variante-a.css` en dur ; le chargeur `?variante=` et la barre de comparaison (`js/variantes.js`) sont retirés de la page. `css/variante-b.css`, `css/variante-c.css` et `js/variantes.js` restent sur le disque mais sont gitignorés (non publiés). Cache-bust des CSS/JS : `?v=20261220`.
- **Installateur Windows 1.5.0** : release GitHub `v1.5.0` créée sur `aiglonse9315-hue/mygamingtips-site` avec `MyGamingTips-Setup-1.5.0.exe` (copie de `D:\NONO\Projetapps\Zproject\mydesktopTip\dist\MyGamingTips Setup 1.5.0.exe`, 126 704 757 octets, SHA-512 identique à `latest.yml`) ; les deux liens « Télécharger pour Windows » de `index.html` pointent dessus (au lieu de la 1.4.2).
- `.gitignore` : `miniatures/`, `graphify-out/` et `Conversationini.txt` ne sont jamais publiés.
- Après la mise en ligne (retour client : « assombris un peu le buisson, on ne le voit pas très bien, et dessine le levier caché ») : dans le jeu de la télé (`generer_final.py`), `buisson()` est plus sombre (`BUISSON_SOMBRE`, liseré vert nuit, ombres, reflets) et se détache de l'herbe ; `levier()` est redessiné (socle de pierre, tige de métal, pommeau rouge, il bascule quand le héros le tire) et posé **devant** le buisson dès qu'il est trouvé (avant, il était peint derrière et restait invisible). Seule `final-ecran.webp` est régénérée.
- Tout le travail local non commité des sessions du 2026-11-19 au 2026-12-20 (captures, traductions, CSS, générateurs, planches) part avec ce commit.

Demande du client sur la version A+ (`?variante=d`) : le haut de la page et le final. Rien n'est commité ni poussé. **Sauvegarde de l'état précédent de A+** (combat, salles, titre) : `.claude/sauvegardes/version-A+-2026-12-20/` (non versionnée).

- **Le titre en haut est « MyGamingTips. »** (« pourquoi ce n'est pas My Gaming Tips le titre en haut ? »). `index.html` : le `<h1>` commence par `<b class="hero__marque">MyGamingTips</b>`, masqué partout par `css/components.css` sauf dans A+ ; il est donc aussi dans le titre lu par les moteurs et les lecteurs d'écran, sans changer la V1. Dans A+ il reprend le **logo textuel de l'app fourni par le client** (`assets/logo/logo1.jpg`, 349×65) : dégradé `#833BF1` → `#5B78F6` → `#34B7FF` → `#03D9FF` en `background-clip: text`, et le point cyan lumineux (`::after`). La promesse « Chaque jeu a ses meilleurs contenus, triés et vérifiés. » tient une ligne plus petite dessous (`--promesse`, qui est aussi la taille du `<h1>` : une grande police sur lui agrandissait la hauteur de la ligne de la promesse). Le premier enfant du titre n'étant plus un `<span>`, les sélecteurs `span:first-child` de `variante-a.css` et `variante-b.css` sont devenus `span:first-of-type`.
- **Joueurs des bornes de gauche repeints au pixel réel** (« peu détaillés ») dans `generer_pixelart_hd.py` (`joueur()`, `spectateur()`) : plus grands (les mains arrivent au pupitre : la gauche serre le manche, qui bouge, l'index droit tape un bouton qui s'allume), vêtements plissés et tramés, cheveux à mèches, liseré cyan de l'écran. 0 : sweat à capuche vert, manette imprimée, casque audio ; 1 : blouson universitaire magenta à manches blanches et grand M, casquette ; 2 : blouson cyan à bande réfléchissante, sac à dos et porte-clés, queue de cheval. Le spectateur (de profil, gobelet et paille) est repeint de même.
- **La guirlande « de Noël » est remplacée** par un plafond de salle d'arcade : poutre en treillis, trois lyres qui éclairent le fronton de leur borne, la manette au néon (gardée), un tableau « HI-SCORE » en diodes dont le score grimpe, un caisson « INSERT COIN ». L'étoile et l'éclair sont retirés.
- **La salle de droite n'est plus la gauche retournée** (« on voit trop la reprise des items à droite et à gauche… pour ne pas avoir l'impression d'un mode miroir ») : `salle_droite()` peint une autre scène, sans `--miroir` dans le CSS : une boule à facettes qui sème des éclats, une **machine à pince** « PRIZE » (ampoules en chenillard, vitrine de peluches, la pince descend, attrape, remonte et lâche la prise au-dessus du bac) guidée par un **enfant** juché sur un marchepied (sweat à capuche à oreilles de chat et sa queue, chaussettes rayées), un **copain vu de face** qui applaudit puis lève les bras quand la pince attrape, et une **borne de danse** « DANCE » (enceintes qui battent, flèches qui montent à l'écran, barre d'appui, plateau dont les flèches s'allument sous les pieds) où une **danseuse** (chignons, blouson court à note de musique, jupe plissée qui s'évase au saut) enchaîne huit pas.
- **⚠️ ÉTAT ACTUEL DU FINAL (remplace la description historique ci-dessous) : le joueur style manga** (demande du client : « le personnage qui joue devant sa tv est mal fait, je veux un perso style manga qui joue en mangeant des chips, qui perd ses parties puis une idée comme la bulle ; on évite les confettis sur le personnage, à la limite dans le jeu à la télé ; cela termine avec le logo `logo1.jpg` qui reste 5 secondes puis disparaît progressivement pour redémarrer sur la scène propre ; full pixel art HD style japonais, très détaillé »).
  - **`generer_manga.py`** (nouveau) peint le joueur : affalé dans un pouf rose, corps de profil vers la télé, **tête de trois quarts** pour lire ses grands yeux (cils épais, iris dégradé violet → cyan, deux reflets), cheveux indigo en épis avec reflets mèche par mèche, frange en pointes, casque cyan autour du cou, sweat lilas (capuche, poche, cordons, étoile rose), jogging à bande blanche, chaussettes ; sachet de chips doré au sol, canette, tapis. **Ombrage « anime »** : chaque pièce peinte en aplat puis `modeler(cel=True)` (ombre franche, éclat net, liseré de la télé), contour coloré. Expressions de manga : yeux vides et traits de consternation + **« ガーン »** (choc), veine de colère 💢 + vapeur + « ! » (rage), yeux fermés heureux, **« ポリポリ »** quand il croque (katakana en pixels, `onomato()`), yeux étoilés de l'idée (ampoule), regard décidé, étincelles de victoire (**plus de confettis sur lui**).
  - **Histoire** (`SEQUENCE` dans generer_final.py, 17 tours de 1,1 s ≈ 18,7 s) : il joue en grignotant → attrape une chips et la croque → perd (choc) → rejoue → perd encore (rage) → ouvre MyGamingTips (la bulle et l'astuce en 3 cases) → l'idée → rejoue, décidé → l'escalier, la montée → CLEAR (+ **confettis dans le jeu**, à la télé) → feu d'artifice dans le jeu, il fête → **le logo** (logo textuel de `logo1.jpg`, halo violet/cyan, sur un voile de nuit plein qui cache toute la scène) ~5,5 s → **fondu en paliers** vers la toute première image (scène propre), la boucle repart.
  - **Ses bulles parlent la langue du site** (demande du client : « Mince, Zut en français, Damn, Come on en anglais… ») : quand il croque, au choc, à la rage et à la victoire, une petite bulle de BD (blanche, cerclée, pointe vers sa bouche) dit `REPLIQUES[langue]` (generer_manga.py) : fr « Miam ! / Mince ! / Zut ! / Ouais ! », en « Yum! / Damn! / Come on! / Yes! », de, es, it, pt, ru, ar, hi, ja (« ポリポリ / ガーン / もう〜! / やった! »), ko, zh. Le texte est écrit par les polices système de chaque écriture (ffmpeg drawtext + HarfBuzz/FriBidi : l'arabe se lie, le devanagari s'assemble ; Segoe UI Black, Segoe UI Bold, Nirmala, Yu Gothic, Malgun, YaHei), puis seuillé pour un trait au pixel net (`texte_net()`). En arabe, le « ! » est placé en tête de chaîne pour qu'il s'affiche à gauche. **Une planche par langue** `final-bulles-<langue>.webp`, de la même grille que `final-joueur.webp` et transparente ailleurs (quelques Ko) ; le CSS la pose en second fond du `::before` du joueur, choisie par `html[lang|="…"]` (`--bulles`) : les mêmes animations de position font défiler les deux couches ensemble, sans JavaScript, et changer de langue change la bulle. Les onomatopées dessinées à la main (`onomato()`) ne sont plus utilisées pour lui.
  - Planches : `final-joueur.webp` 12 états × 12 images (201 Ko), `final-ecran.webp` 10 états × 8 images (140 Ko) ; l'ancien rideau en iris de la télé est retiré. **Le générateur réécrit lui-même les `@keyframes va-joueur-etat` et `va-ecran-etat`, `--r` et la durée `calc(17 * var(--tour))` dans `css/variante-a.css`** (`ecrire_css()`) : ne pas les modifier à la main. L'ancien joueur (fauteuil, ancien personnage, confettis) est retiré de generer_final.py, qui garde la télé, le jeu, la manette, le poing, le téléphone, le logo et les outils de volume.
- **Nouveau final, joyeux** (historique, remplacé ci-dessus) (« un joueur bloqué qui, en consultant MyGamingTips, trouve la solution dans son jeu ») : `python generer_final.py` (ffmpeg requis) peint `assets/pixel-hd/final-joueur.webp` (300×200, 9 états de 12 images, 133 Ko) et `final-ecran.webp` (330×200, 8 états de 8 images, 33 Ko), qui remplacent les 530 Ko du combat. Boucle de 12 tours de 1,1 s : dans son fauteuil de jeu, il tombe deux fois dans le gouffre de son jeu de plateforme (« ?! », soupir, il se gratte la tête ; puis « #@! », la main sur le visage, une goutte de sueur), pose la manette sur ses genoux, prend son téléphone sur la table, ouvre MyGamingTips : une bulle sort du téléphone avec **le logo textuel de l'app** (lu dans `logo1.jpg`, fond rendu transparent) et l'astuce en trois cases (le levier caché derrière le buisson, l'escalier qui monte, le coffre) ; il la lit un tour entier en hochant la tête, l'ampoule s'allume, coche verte ; il repose le téléphone, reprend la manette : le héros tire le levier, l'escalier sort du gouffre, il monte, ouvre le coffre, « CLEAR! », feu d'artifice ; le joueur se lève et bondit manette brandie, une gerbe de confettis en jaillit, il se rassoit, l'écran rouvre en iris sur le début du niveau (ni fondu ni coupe). Le jeu dans l'écran est peint en pixels doubles. Dessins originaux.
  - **Le joueur a été repris** après un premier jet jugé « jambe / corps d'un seul bloc, animation trop grossière » (le client a gardé la télé : « le sprite de la télé est super ») : il est peint **pièce par pièce**, chacune sur son calque et cernée (`piece()`) : cuisse, genou, mollet galbé, ourlet, plis derrière le genou et couture du jean ; baskets à semelle épaisse, bande magenta, lacets, languette ; sweat avec bord-côte, poche kangourou, plis du ventre, couture d'épaule, capuche, cordons ; bras avec épaule, coude froissé, poignet côtelé ; mains avec doigts repliés et pouce qui tape ; tête avec mâchoire, nez, œil en amande, paupière, sourcil, joue, frange en épis, casque à arceau rembourré, anneau lumineux et micro. Ses poses sont des **images clés** (`CLES`, `POSES`) interpolées en douceur sur **12 images par état** (l'écran garde 8) ; une assertion vérifie que chaque état finit sur la pose par laquelle commence l'état suivant.
  - **La manette a été reprise deux fois.** 1) Peinte de face, elle semblait « face à l'écran, et pas dans les mains du personnage ». 2) Une version de trois quarts (dessus visible en aplats) a été refusée : « la manette doit être comme vue de profil, la scène est vue de côté » et « des shaders de pixel animés en HD, pas un svg qui bouge ». **Version actuelle** (`manette()`, `relief()`, `calque()`, `doigte()`) : **de profil strict**, silhouette en coin (dessus avec deux sticks et deux boutons en dôme, avant épais avec bumper et gâchette violets, dessous creusé où les doigts s'enroulent, poignée qui file vers l'arrière, grain antidérapant), un peu plus grande que nature (à taille réelle, de profil, la main la cachait). Coque **blanc nacré ombré de violet**, peinte par `relief()`, un « shader » au pixel : un champ de hauteur biseauté donne une normale à chaque pixel, lumière diffuse d'en haut à gauche, reflet spéculaire, liseré bleuté de la télé à droite, transitions tramées (Bayer) ; le reflet glisse quand la manette bouge. Barre lumineuse cyan sur la face avant, avec un halo qui éclaire vers la télé. Le poing est à hauteur du corps : dos de la main en volume, doigts sur leurs calques cernés, index recourbé sur la gâchette, pouce couché sur le stick. Animation : le pouce pousse le stick d'un côté puis de l'autre, se lève et retombe ; l'index enfonce la gâchette. La main du fond ne montre que son dos (ses doigts et son pouce sont derrière la manette) ; une main vide est ouverte ; lâchée d'une main, la manette repose sur ses genoux. Planche : `final-joueur.webp` 133 Ko (génération ≈ 40 s).
  - CSS (`variante-a.css`) : `va-joueur-etat` et `va-ecran-etat` choisissent la rangée de chaque planche à chaque tour (une rangée peut revenir) ; `va-cases` fait défiler `--n` images (12 pour le joueur, 8 pour l'écran). Les deux planches sont accolées et centrées (`--rdv`) ; `--px-final` les rétrécit sous 660 px de large. Même chargement qu'avant (`va-entree`, bande `--scene` sous le pied de page, plus petite que pour le combat).
- `generer_combat.py`, `combat-convoi.webp` et `combat-robot.webp` sont retirés du dossier (copies dans la sauvegarde ci-dessus).
- **Contrat automatique sur A+** (`node .claude/outil.mjs verifier d`) : **0 échec sur les 6 combinaisons**. `.claude/contrat.js` mesure désormais la taille du titre sur son plus grand texte affiché (le nom), et non sur la police du `<h1>`. Vérifié aussi en arabe (le nom reste de gauche à droite), en japonais, en thème clair et sur téléphone (pas de défilement horizontal).
- **Toutes les animations de A+ passent par Pixelorama** (demande du client : refaire les animations avec un logiciel de pixel art. Aseprite et son plugin pixel-plugin ont été écartés par le client au profit d'un logiciel libre ; pixel-plugin n'est PAS installé, ses skills ont seulement servi de guide : rampes à teinte décalée, pas de noir pur, pas d'ombrage en coussin, contour sélectif, calques et tags).
  - **Pixelorama 1.2.4** (libre, licence MIT, https://pixelorama.org), version portable dans `.claude/outils/Pixelorama/` (gitignoré, comme les autres outils locaux) ; autre emplacement possible avec la variable `PIXELORAMA=…\Pixelorama.exe`. Sans lui, les générateurs s'arrêtent en disant où le télécharger.
  - **`pixelorama.py`** (nouveau) : écrit un projet `.pxo` (zip : `data.json` + pixels RGBA bruts de chaque cellule, format lu dans le code de Pixelorama 1.2.4, `pxo_version` 8) avec un calque par étape de peinture (`P.etape()` dans les générateurs), un tag par état et la cadence du CSS ; puis **Pixelorama lui-même**, en ligne de commande (`--headless --export --spritesheet`), fusionne les calques et exporte chaque rangée ; ffmpeg ne fait qu'empiler les rangées et encoder en WebP sans perte. Export vérifié exact au pixel près sur un essai (0 écart sur 4 800 pixels, transparences comprises).
  - **Sources `.pxo`** dans `sources-pixelorama/` (gitignoré : 3 Mo, refaites à l'identique par les générateurs) : à ouvrir dans Pixelorama pour voir tourner une animation, calque par calque (ex. `final-joueur.pxo` : décor, joueur, bulles et effets, reflet au sol ; 9 tags d'états).
  - **Les 7 planches du fond passent en WebP sans perte** (`assets/pixel-hd/*.webp`, CSS mis à jour, anciens PNG supprimés) : salle-1 98 → 69 Ko.
  - **Les 5 sprites qui traversent la page sont repeints au pixel réel** dans **`generer_sprites_hd.py`** (nouveau ; les anciennes fonctions en « gros pixels » 3×3 de `generer_pixelart_hd.py` sont retirées) : voitures de sport (carrosserie laquée, passages de roue, jantes à 5 branches qui tournent, pilote casqué, phares et pinceau, néon dessous, fumée, reflet), fusée (fuselage nacré, ailerons roses, hublots, flamme à trois couches qui vacille, astéroïdes), hélicoptère (cabine et verrière, pilote, patins, rotors flous, projecteur qui balaie, feux), soucoupe (dôme et pilote, feux tournants, rayon tracteur à anneaux) et trois créatures (laquées, yeux qui clignent, tentacules qui ondulent), trois avions (grande aile rayée, verrière, hélice, traînées) et nuages en voile. Outils : `volume()` (« shader » au pixel : relief par distance au bord, lumière d'en haut à gauche, reflet sur l'arête éclairée, liseré néon à droite, trame de Bayer), `rampe_hs()` (rampes à teinte décalée), `selout()` (contour sélectif coloré). Mêmes tailles et nombres d'images : le CSS ne change pas.
  - **Puis les salles du haut et le joueur du final ont été repeints avec les mêmes outils** (demande du client : « repeins-les ») : `volume()`, `rampe_hs()` et `selout()` sont désormais dans `generer_final.py`, la base commune (generer_sprites_hd.py et generer_pixelart_hd.py les importent).
    - `volume()` ne trame plus les faces plates (fin du « damier » granuleux) : la face tournée vers le spectateur tombe pile sur une teinte de la rampe, la trame ne reste que dans les bandes de passage entre teintes.
    - Salles : `ToileHD.bloc()` peint désormais chaque panneau en volume au pixel réel (coins arrondis, arêtes en relief) : caisses et frontons des bornes, pupitres, monnayeurs, machine à pince, borne de danse, enceintes, marchepied. `boutons_hd()` repeint les pupitres par-dessus ceux de `g.borne` (manche à boule laquée, boutons bombés qui s'allument, bouton tapé qui s'enfonce, joncs lumineux sur les arêtes). Contours sélectifs colorés (`selout`) au lieu du trait noir. `generer_pixelart.py` (version A) n'est pas touché.
    - Final : fauteuil (roulettes, étoile, vérin chromé, assise et dossier capitonnés, coussin, passepoil néon), accoudoir et table (plateau, pied, canette, téléphone) modelés en volume ; chaque pièce du joueur et de la manette reçoit un contour sélectif coloré au lieu du trait noir ; la manette passe par `volume()` (plus de points blancs épars). **La télé (final-ecran) n'est pas modifiée** : le client l'aime telle quelle.
    - **Puis les personnages** (demande du client) : `modeler()` (generer_final.py) donne du volume à un personnage déjà peint sans perdre son détail : sa silhouette donne un relief arrondi et une normale par pixel ; chaque pixel s'éclaircit côté lumière (en haut à gauche) ou s'assombrit de l'autre côté, par crans de teinte décalée (`decale()` : vers le jaune en clair, vers le violet en sombre), tramés seulement dans les bandes de passage, avec un liseré bleuté de la lumière des écrans à droite. Le joueur du final est modelé **pièce par pièce** (`piece()` : cuisse, mollet, buste, bras, tête… sauf la manette, déjà en volume) ; dans les salles, les joueurs de dos, le spectateur, l'enfant, l'ami et la danseuse sont peints sur un calque à eux (`persos`), modelés, puis posés. Retour client « les pieds de la danseuse sont un peu carrés » : ses baskets (des rectangles de 13×9 px) sont redessinées de dos au pixel réel (`basket_de_dos()` : contrefort bombé qui se resserre vers la cheville, semelle épaisse arrondie cerclée de cyan, col rembourré, languette de talon magenta).
    - Planches : salle-1 et salle-2 ~70 Ko, final-joueur 9 états × 12 images ; contrôle `verifier d` à 0 échec.

## Modifications de la session du 2026-12-19 (Claude Code)

**Nouvelles captures de l'app (interface Guide / Patch / MoD / Liens).** Le client a déposé `assetV2/` (gitignoré, 193 fichiers : `telephone/` 9 écrans × 12 langues, `windows/` 7 écrans × 12 langues). Rien n'est commité ni poussé.

- `python integrer_assetV2.py` (nouveau, ffmpeg requis, Pillow absent du poste) convertit les sources en 204 WebP sous les noms attendus par le site. Table de correspondance dans le script :
  - téléphone : `accueil nuit` → `home`, `daynight/night` et `promo/promo-screen` ; `accueil jour` → `daynight/day` ; `mesjeux` → `mygames` ; `playlist categorie` → `playlist-genre` ; `playlist jeu` → `playlist-game` ; `plus` → `abo` ; `profil haut` → `profile` ; `profil contributeurs` → `contributors` (nouveau) ;
  - Windows : `acceuil` → `home` ; `mesjeux` → `mygames` ; `playlist jeu` / `playlist genre` ; `configuration` (nouveau, traduit) ; `fondvideo` → `overlay-bg` et `devantvideo` → `overlay-player` (nouveaux, traduits).
  - Non utilisés : `profil langue` (aucun emplacement dans la page) et `windows/01.jpg` (la poignée repliée).
- `index.html` : la démo overlay (fond + lecteur) et la capture « 12 langues » de la galerie passent sous `data-windows-screen` (donc traduites comme les autres) ; le téléphone de Communauté affiche `contributors` au lieu de `profile` ; attributs `width`/`height` des captures Windows corrigés (672×820, lecteur 1132×1000).
- Formats : les 5 fenêtres de la galerie ont désormais presque le même format (672×820, accueil ≈ 672×780). Les 3 variantes et la V1 (`.overlay-demo__player`) sont ajustées à ces ratios ; dans A, les légendes de la galerie passent sous leur capture sur téléphone.
- `compresser_images_web.py` n'écrase plus une WebP plus récente que son original (les anciens originaux restent dans `assets/screenshots/`).
- Contrat automatique après intégration : A, B, C = 0 échec ; V1 = mêmes défauts qu'avant.
- Poids : 26 Mo de WebP servies (13 Mo avant) : les captures téléphone sont en 1280×2772.

**Choix du client (même jour) : la version A « Enseignes néon »**, à pousser vers l'arcade en gardant du néon sur les menus. Deux demandes traitées :

- **Fond en pixel art qui raconte l'histoire du jeu vidéo au défilement** (`css/variante-a.css`, partie 2). Les 8 `.gbg__particle` de la V1 deviennent des sprites : rangées de bornes d'arcade avec leurs joueurs, créatures, vaisseau, voitures, hélicoptère, avions, robot ; `.gbg__grid` devient un sol en damier. Leur trajet suit le défilement (`animation-timeline: scroll()`, repli en boucle lente sans cette fonction) ; seules leurs 2 images alternent seules. Masqués en `data-power="low"`, figés en mouvement réduit. Sprites PEINTS par `python generer_pixelart.py` (formes ombrées par le code, rampes de 5 teintes, contours, ombres portées, reflets au sol ; 4 à 8 images par scène → planches `assets/pixel/*.png`, dessins originaux, sans dépendance). Première version en grilles de caractères jugée « grossière » par le client et remplacée le même jour. L'alternance des images se fait par translation d'une bande (compositeur) ; les scènes qui traversent n'existent que si le navigateur gère `animation-timeline: scroll()` (Chrome 115, Safari 26, Firefox 159), sinon seules les bornes restent, immobiles.
- **Démo vidéo Windows** : la capture « devantvideo » montrait toute l'app avec la vidéo devant (« un menu dans le menu »). `integrer_assetV2.py` n'en garde que la fenêtre du lecteur (recadrage 940×612) ; la scène montre l'app entière et seul le lecteur vient se poser dessus. Les captures « devantvideo » FR (que le client n'aime pas), AR et HI (cadrage différent) sont remplacées par celle de EN en attendant (`SOURCE_DE_REMPLACEMENT` dans le script).
- **Skills demandés par le client « pour la session seulement »** : `heydamir/unslop`, `googlechrome/modern-web-guidance`, `cloudflare/security-audit-skill`, clonés dans le dossier temporaire de la session, lus, non installés. Aucun audit de sécurité lancé.
- **Textes mis à jour à la demande du client** (page et 12 locales) : « +380 jeux référencés » (était +120, en dur dans `index.html`), « plus de 20 000 contenus » (était 9 000, y compris la stat « +20 000 »), « afin de présenter un contenu de qualité », et **tous les tirets longs supprimés** (remplacés par une virgule, par « : » dans les titres ; en russe le tiret de copule est simplement retiré). Dans les 11 autres langues seuls les chiffres et les tirets ont changé.
- **Sauvegarde de la version A** : `.claude/sauvegardes/version-A-2026-12-19/` (habillage, sprites, générateur, page, locales ; non versionnée). Pour restaurer, recopier les fichiers aux mêmes chemins.
- **Essai « A+ » : pixel art haute définition** (`index.html?variante=d`, bouton « A+ » de la barre). C'est la version A avec `data-pixel="hd"` sur `<html>` : même feuille `css/variante-a.css`, un bloc `&[data-pixel="hd"]` y remplace les planches par celles de `assets/pixel-hd/`, peintes par `python generer_pixelart_hd.py` (3 pixels réels par pixel de A, ~400 Ko au total). Ce script réutilise `generer_pixelart.py` sans le modifier et ajoute : lignes de balayage et lueur des écrans, guirlande, enseignes au néon, spectateur, néon et phares des voitures, projecteur de l'hélicoptère, soucoupe et rayon, nuages, astéroïdes, drone. Si A+ est retenue : garder le bloc HD, supprimer `assets/pixel/` et l'entrée « A » ; sinon supprimer le bloc, `assets/pixel-hd/`, le script HD et l'entrée « d » du chargeur.
- **Phrase du mode jour et nuit** (demande du client, 2026-12-20) : « L'arcade vivante la nuit. Le guide lisible de jour aussi. » remplace « Le repli lisible le jour. » aux trois endroits où elle figure en français (`features.f4_desc`, `personalize.title`, `personalize.caption`, dans `index.html` et `locales/fr.json`). Les 11 autres langues ont été retraduites dans le même sens (« le guide lisible de jour aussi »), sur les mêmes trois clés ; ces traductions n'ont pas été relues par un locuteur natif.
- **Final de A+ : le combat au pied de la page** (2026-12-19/20 : convoi blindé contre robot marcheur cyclope, méga-explosion, fumée qui se dissipe). **Remplacé le 2026-12-20** (voir la session ci-dessous) ; script, planches et CSS sauvegardés dans `.claude/sauvegardes/version-A+-2026-12-20/`.
- **Attendu du client pour finir la démo** : une capture ÉLARGIE de l'app sans la vidéo (même cadrage que « devantvideo »), et la capture « devantvideo » FR refaite. B et C ne reçoivent pas le fond en pixel art.

**À décider avec le client** : les textes parlent encore de « vidéos, guides et liens » et de « Playlist par genre » alors que les captures montrent Guide / Patch / MoD / Liens et « Par catégorie » ; les 5 anciennes WebP `assets/screenshots/windows/windows-*.webp` ne sont plus référencées (toujours versionnées) ; la relecture contradictoire des 3 variantes (lancée le 2026-11-19) a été interrompue avant la fin.

## Modifications de la session du 2026-11-19 (Claude Code)

**Passation de propriété.** Le client a confié à l'assistant la propriété du code, sa maintenance à long terme et les décisions de conception (« si tu as des questions demande-moi »). Rien n'a été commité ni poussé pendant cette session : le site en ligne est inchangé.

**Demande.** « 3 versions dérivées de ce site, attention les blocs de texte sont associés à leur image », thème « néon, Arcade, violet, cyan ». Réponses du client aux questions de cadrage :
- nouvelles catégories de l'app (Patch, Mod, Astuce ex-« Vidéo », Liens) : **ne pas en parler encore** sur le site, garder textes et captures actuels ;
- boutons Google Play (`href="#play-store"`, sans cible) : **laisser tels quels** pour l'instant ;
- verdict sur la V2 expérimentale : « Au final j'ai moins aimé, les animations répétitives, le manque de couleur, ton uni, disparition de l'encadré avec les animations en bas de page pour remettre un encadré basic. » → garder de la couleur, de la lumière, des animations variées et **l'affiche promo animée**.

### Les 3 variantes : trois habillages CSS du même site

| URL | Fichier | Direction | Matière |
|---|---|---|---|
| `index.html?variante=a` | `css/variante-a.css` | **A — Enseignes néon** | lumière en traits sur la nuit : titres en tubes de contour, caissons sombres, nappes de couleur par section |
| `index.html?variante=b` | `css/variante-b.css` | **B — Affiche électrique** | la langue de l'affiche promo étendue au site : champs de couleur coupés en biais, coutures en éclair, capitales condensées penchées |
| `index.html?variante=c` | `css/variante-c.css` | **C — Salle d'arcade** | caissons pleins rétro-éclairés, bornes encadrées, moquette d'arcade ; la plus colorée |

- **Même DOM, mêmes scripts, mêmes locales, mêmes images** : les paires texte ↔ image sont conservées par construction. `index.html` sans paramètre reste la V1.
- Chargeur : petit script dans le `<head>` de `index.html` (liste fermée `v1|a|b|c`), qui pose `id="variante-x"` sur `<html>` et charge le CSS de la variante après ceux de la V1. `js/variantes.js` affiche la barre **V1 / A / B / C** en bas de l'écran (`?variante=v1` = la V1 avec la barre) et retombe sur la section qu'on regardait.
- Chaque habillage est écrit en **CSS imbriqué** sous `#variante-x { … }` (navigateurs de 2023 et plus ; un navigateur plus ancien affiche la V1). Ce scope bat toutes les règles de la V1 : thème clair, arabe, `data-power`, états `.is-*` y sont redéclarés.
- Méthode : 6 directions conçues en parallèle, 3 juges (avocat du client, directeur de création, intégrateur) ; trio retenu à l'unanimité. Écartées : cartes à collectionner, magazine gaming, écran de sélection.
- Différence voulue sur téléphone pour la section mobile : A = grille 2 colonnes en quinconce, B = grille 2 colonnes de cadres d'affiche, C = carrousel horizontal de sélection (le seul défilement horizontal du site). Dans les trois, le texte est SOUS son téléphone (demande répétée du client).
- **Quand une version est retenue** : fusionner son habillage dans les CSS du site (ou le garder comme couche), supprimer les deux autres fichiers, le chargeur du `<head>` et `js/variantes.js`, puis mettre à jour le cache-bust `?v=` (le CDN garde CSS et JS une heure).

### Correctifs de la base commune (profitent aussi à la V1)

- **Captures dans la mauvaise langue** (`js/mobile-i18n.js`, `js/windows-i18n.js`, `js/promo.js`) : au chargement les trois scripts demandaient le jeu anglais avant de connaître la langue (1,1 Mo téléchargé pour tous), et la dernière image ARRIVÉE gagnait : une page française pouvait garder des captures anglaises. Le `boot()` est supprimé (i18n.js émet toujours `mgt:langchange`), une garde `wanted` ignore les préchargements périmés, et la mémoire « par catégorie » devient une garde par image (`home` et `profile` existent en double).
- **Changements de langue rapprochés** (`js/i18n.js`) : seule la dernière langue demandée s'applique (`requestedLang`).
- **Arabe** : le lien d'évitement en `left:-9999px` créait 9 999 px de défilement horizontal (`css/base.css`, sorti par le haut désormais) ; « +120 » et « 9 000+ » s'affichaient à l'envers (`css/components.css`, `direction: ltr`).
- **Japonais** : kanji et kana dessinés avec la police chinoise à cause de l'ordre de la pile (`css/tokens.css`, `:root:lang(ja)`).
- **Titre du héros** : espace parasite avant la virgule (« contenus , triés ») due à un retour à la ligne entre deux `<span>` (`index.html`).
- `.gitignore` : `.claude/` ignoré (le dépôt EST le site déployé).

### Outils locaux (`.claude/`, jamais déployés)

- Serveur : configuration `site` de `.claude/launch.json` → `python .claude/serveur.py` sur http://localhost:8765 (sans cache).
- `node .claude/outil.mjs capture <v1|a|b|c> [--lang fr] [--theme dark] [--w 1440] [--h 900] [--sel "#mobile"] [--scale 0.6] [--reduce] [--out DOSSIER]` : captures headless en temps réel (page entière en planches).
- `node .claude/outil.mjs verifier <v1|a|b|c> [--rapide]` : exécute `.claude/contrat.js` sur 6 combinaisons largeur × thème × langue. Le contrat reprend ce que le client a déjà fait corriger : pas de défilement horizontal, chaque texte plus proche de SON image que de toute autre et jamais au-dessus, numéro dans le tiers haut de l'illustration, aucun chevauchement, captures dans la langue de la page, menu de langue, tiroir, démo overlay, bascule jour/nuit, affiche animée et non rognée, stats encadrées, tailles de texte, longueur de page. **La V1 y échoue sur 64 points** (référence du 2026-11-19).

### Défauts de la V1 relevés et NON corrigés (à décider avec le client)

- Thème sombre (le défaut) : `css/components.css` l.2313-2323 force `position: relative` sur les badges ; ceux du héros passent dans le flux et le téléphone du héros tombe à 241 px de large à 1440, 89 px à 1024, **26 px à 820** ; les numéros 01-06 descendent à mi-hauteur des téléphones.
- Section mobile sur téléphone : chaque légende est à 10 px de son téléphone et à 1-3 px du suivant.
- Affiche promo : boîte figée à 323 px, titre sur 4 lignes sur grand écran, badge Google Play rogné en français et en allemand.
- Lisibilité : corps 14 px, légendes 12 px, badges 9 px, h2 = h3 ; 44 à 47 animations infinies ; page de 18,7 écrans sur téléphone.
- Liens morts : `#play-store` (3 boutons), « À propos / Confidentialité / Contact » du pied (`href="#"`), 2e lien « Fonctionnalités » du tiroir qui pointe vers Personnalisation.
- Contenu : 16 chaînes parlent encore de « vidéos / guides / liens » ; promesses contradictoires (sans pub / pub hors Plus, sans compte / compte Google, Windows « gratuit » / réservé à Plus, « pas un algorithme » / « proposé par un algorithme », « vérifié par la communauté » / IA puis humain).
- SEO : `aggregateRating` 5.0 sur 1 avis auto-attribué dans le JSON-LD, `canonical` vers un domaine pas encore branché, `og:image` relative, pas de `hreflang`.
- Images : les captures Windows sont déclarées 1280×720 alors qu'elles sont en portrait et de tailles variables selon la langue (saut de mise en page au chargement).

Le détail vérifié de ces constats est conservé en local dans `.claude/dossier/` (non versionné) : 7 cartographies (`css-sections`, `css-fondations-effets`, `js-contrat-dom`, `i18n-contenu`, `historique-gouts-client`, `v2-experimentale`, `audit-a11y-ux-v1`), le brief de conception (`brief-conception.md`), les règles d'écriture d'un habillage (`contrat-skin.md`) et le plan de chaque variante (`plan-a/b/c.md`, avec les corrections du jury). **À lire avant de retoucher une variante** : `historique-gouts-client.md` résume 64 tours de retours du client (ce qu'il a déjà fait corriger, et combien de fois).

## Modifications de la session du 2026-09-12 (après la passation)

- **Sous-titre panneau Plus (version finale)** : « L'application est gratuite, **les membres Plus** auront accès à : » — le fragment « les membres Plus » est doré + gras (`<strong class="plus-gold">`), il introduit la liste des bénéfices. Décliné dans les 12 langues. Remplace l'ancienne formulation « seul le menu Ma Playlists est réservé aux membres Plus ».
- **Performance images (résout le problème ouvert ci-dessous)** : 162 copies WebP (qualité 85, dimensions d'origine, aucune image source modifiée) générées à côté des originaux dans `assets/screenshots/**` + `assets/promo-hero-social.jpg` pour l'og:image. `index.html`, `js/mobile-i18n.js`, `js/windows-i18n.js` et `js/promo.js` référencent les `.webp`. **148 Mo → 13,4 Mo servis (−91 %)**. Régénérer avec `python compresser_images_web.py` après ajout d'images.
- **Repo allégé + push (2026-09-12, feu vert utilisateur)** : les 162 originaux remplacés ont été retirés du suivi git (`git rm --cached`) et sont **gitignorés** (`.gitignore` : `assets/screenshots/**/*.jpg|jpeg|png` + `assets/promo-hero.png`) — ils **restent sur disque** comme sources de régénération. Ne jamais committer de jpg/png sous `assets/screenshots/` : convertir en WebP d'abord. Commits poussés vers `origin/main` (GitHub → déploiement Cloudflare Pages auto).
- **Badge « Accessible en mode Plus »** : pilule dorée (★) à côté de l'eyebrow « Le compagnon Windows », clé i18n `windows.plus_badge`, traduite dans les 12 langues. Styles `.badge-plus-pill` (components.css).
- **Sous-titre panneau Plus** : le fragment « réservé aux membres Plus » (équivalent par langue) est doré + gras via `<strong class="plus-gold">` dans `plus.subtitle` (12 locales). Attention : `.t-body strong` (base.css) écrase la couleur — le sélectur est donc `.t-body .plus-gold`.
- En thème clair, badge et fragment passent en or foncé `#8A6D00` (lisible sur blanc).
- Cache-bust : `?v=f6bf7cf`.

## Historique (fin de la conversation initiale)

- Sous-titre du panneau pub rendu générique (`promo.subtitle` : « Vos vidéos d'astuces et liens pour tous vos jeux préférés et plus »), traduit dans les 12 langues.
- Microcopy de téléchargement (`download.microcopy`) : « Aucune publicité en compte Plus. Aucun compte requis, seul votre compte Google sert à vous authentifier. Aucune collecte excessive. »
- Barres de titre macOS retirées des 5 aperçus de la galerie Windows.
- Espacement +25 px entre les bénéfices et les encadrés Mensuel/Annuel (section Plus).

## V2 expérimentale (locale uniquement — 2026-09-12)

**`D:\NONO\Projetapps\Zproject\SiteMygamingTip-V2\`** : refonte « Dark Neon Arcade » demandée par l'utilisateur pour épater, **hors du dépôt git** (aucun impact site en ligne/GitHub). Basée sur les mêmes WebP/locales (copiés). Stack : HTML/CSS/JS vanilla + **Anime.js v4** (UMD local `js/vendor/`) + **Lenis** (scroll fluide) + polices **Chakra Petch / Share Tech Mono** (woff2 locaux). Nouveautés : titre héros à décodage scramble, particules canvas + grille néon en perspective, scanline CRT, tilt 3D du téléphone, marquee de jeux, bento features, stats compteurs, démo overlay Windows (stage desktop cliquable), pills de démo langue, jour/nuit, panneau Plus. Tester : `cd SiteMygamingTip-V2 && python -m http.server 8901` → http://127.0.0.1:8901. L'utilisateur décidera si elle remplace un jour la V1.

**Retours V2 corrigés (même jour)** : (1) scramble héros adouci — décodage gauche→droite, seulement 3 caractères actifs au front, ~1,4 s, plus de tremblement ; (2) pills de démo langue = les 12 langues ; (3) étagère mobile + typo + container agrandis pour grands écrans/4K (paliers 1800px/2400px), scroll-snap conservé sur téléphone ; (4) **bug de ratios corrigé** : reset `img { height: auto }` indispensable (sinon la hauteur d'attribut figeait et étirait les images) + attributs width/height réels par capture + cache-bust `?v=r2` sur CSS/JS ; (5) dernier écran promo intégré dans un panneau dédié (titres promo.*, chips stores) dans la section téléchargement.

## Problème ouvert (hors incident 413)

~~Le site sert des images très lourdes~~ **Résolu le 2026-09-12** : le site sert les copies WebP ET les originaux ont été retirés du dépôt git (voir « Dernières modifications »).

*2e nettoyage (même jour)* : `assets/screenshots/mobile/` (9 JPG, jamais référencés par le site) a aussi été retiré du repo et est couvert par le `.gitignore` — conservé sur disque + miroir `miniatures/`. **Aucun jpg/png d'`assets/screenshots/` n'est donc plus versionné.**

Ne restent en attente de tri par l'utilisateur (« plus tard ») :
- fichiers non suivis : `Conversationini.txt` (à ne jamais committer), `generer_miniatures.py`, `miniatures/` (32 Mo, usage IA uniquement).
