# -*- coding: utf-8 -*-
"""
Le joueur du final de la version A+ (?variante=d), refait en style manga à la demande du client : « un perso style
manga qui joue en mangeant des chips, qui perd ses parties puis une idée (la bulle MyGamingTips) ; pas de confettis sur
le personnage ; cela termine avec le logo, qui reste 5 secondes puis disparaît progressivement pour redémarrer sur la
scène propre ; full pixel art HD style japonais, très détaillé ».

Affalé dans un pouf face à la télé (corps de profil, tête de trois quarts pour qu'on lise ses grands yeux), cheveux en
épis indigo et leur reflet en anneau, casque cyan, sweat lilas, pantalon de survêtement, chaussettes ; un sachet de
chips au sol. Ombrage « anime » : chaque pièce est peinte en aplat puis modelée en ombre franche (modeler(cel=True)),
cernée d'un contour coloré. Ce qu'il dit s'écrit dans la langue du site, dans des bulles à part (bulles()).

États (12 images chacun, une rangée de final-joueur.webp) : voir ETATS. La planche passe par Pixelorama
(generer_final.main). Dessins originaux.
"""
import math
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

import generer_final as F
import pixelorama as P
from generer_final import (CYAN, ECRAN_LUMIERE, LUMIERE, MAGENTA, OR, TRAIT, VERT, VIOLET, Fine, alpha, boite_de, dedans,
                           doux, entre, hexa, melange, modeler, ovale, rampe_hs, rect_v, selout, unite, volume)

LJ, H, SOL, NJ = F.LJ, F.H, F.SOL, F.NJ
ETATS = ("0 joue en grignotant", "1 attrape une chips", "2 perd : le choc", "3 perd encore : la rage",
         "4 ouvre MyGamingTips", "5 l'idée", "6 rejoue, décidé", "7 gagne", "8 fête sa victoire",
         "9 le logo apparaît", "10 le logo", "11 fondu vers la scène de départ")

PEAU = rampe_hs("#FFD9BE", 8, .05)
CHEVEUX = rampe_hs("#4B52C2", 8)
SWEAT = rampe_hs("#C8B8FF", 8)
JOGGING = rampe_hs("#33408A", 8)
CHAUSSETTE = rampe_hs("#EEF0FF", 7, .04)
POUF = rampe_hs("#E8358F", 8)
SACHET, ETIQUETTE, CHIPS = rampe_hs("#F5B41C", 8), rampe_hs("#E8304A", 8), rampe_hs("#F7CC55", 7)
CASQUE = rampe_hs("#19C9EA", 8)
TAPIS = rampe_hs("#5B3AA8", 8)
BLANC_OEIL, PUPILLE = hexa("#F6F4FF"), hexa("#150A30")
IRIS = (hexa("#24104F"), hexa("#4428A8"), hexa("#7048E8"), hexa("#3FC8F0"), hexa("#A8F2FF"))
BOUCHE, LANGUE, ROSE = hexa("#5A1028"), hexa("#FF7A9A"), hexa("#FF8AB0")
TRISTE = hexa("#5B4BD8")


# ================================================================ outils
def os_(k, a, b, r0, r1, c):
    """Un segment de membre en aplat : un fuseau arrondi de a à b, épais de r0 puis r1 (l'ombre viendra du modelé)."""
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    n2, m = dx * dx + dy * dy or 1, max(r0, r1) + 1

    def teinte(x, y):
        q = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / n2))
        ex, ey, rr = x - ax - dx * q, y - ay - dy * q, r0 + (r1 - r0) * q
        return c if ex * ex + ey * ey <= rr * rr else None
    k.zone(min(ax, bx) - m, min(ay, by) - m, max(ax, bx) + m, max(ay, by) + m, teinte)


def remplir(k, forme, boite, c):
    x0, y0, x1, y1 = boite
    k.zone(x0, y0, x1, y1, lambda x, y: c if forme(x, y) else None)


def piece(c, dessin, pts, m=22, cel=True):
    """Une pièce du personnage sur son calque : peinte en aplats, modelée en ombre franche (et bordée de la lumière de
    la télé), cernée d'un contour coloré, puis posée sur le personnage."""
    boite = (max(0, int(min(x for x, y in pts) - m)), max(0, int(min(y for x, y in pts) - m)),
             min(LJ - 1, int(max(x for x, y in pts) + m)), min(H - 1, int(max(y for x, y in pts) + m)))
    k = Fine(LJ, H)
    dessin(k)
    if cel:
        modeler(k, boite, 4.5, gain=2.2, lisere=ECRAN_LUMIERE, force=.6, cel=True)
    selout(k, boite=boite, force=.74)
    c.coller(k, boite=boite)


def etoile(t, x, y, r, c=LUMIERE):
    """Étincelle à quatre branches, cœur blanc."""
    for i in range(1, int(r) + 1):
        a = alpha(c, 255 - i * 140 // int(r + 1))
        for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)):
            t.pt(x + dx, y + dy, a)
    t.pt(x, y, LUMIERE)
    if r > 3:
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            t.pt(x + dx, y + dy, alpha(c, 160))


# ================================================================ la tête, style manga
def oeil(k, cx, cy, w, h, mode, regard, loin=False):
    """Un grand œil d'anime : cils épais qui s'envolent au coin extérieur, iris dégradé violet → cyan, pupille, deux
    reflets. Modes : normal, bas (il lit), brille (l'idée : un reflet en étoile), decide (plissé), choc (vide),
    rage, mi (paupière basse), ferme, heureux (^)."""
    coin = -1 if not loin else 1                                          # côté du coin extérieur
    if mode in ("ferme", "heureux"):
        for i in range(int(w) + 2):
            x = cx - w / 2 + i
            d = (x - cx) / (w / 2 + 1)
            y = cy + 1 - (2.6 * (1 - d * d) if mode == "heureux" else -.6 * (1 - d * d))
            k.rect(x, y, 1, 2, TRAIT)
        return
    ouverture = {"mi": .55, "decide": .7, "rage": .75}.get(mode, 1)
    hh = h * ouverture
    yb = cy + h / 2                                                       # bas de l'œil
    yt = yb - hh
    blanc = lambda x, y: ((x - cx) / (w / 2)) ** 2 + ((y - (yt + yb) / 2) / (hh / 2)) ** 2 <= 1 and (mode != "rage" or y > yt + (x - cx) * -coin * .35 + 1)
    remplir(k, blanc, (cx - w, yt - 2, cx + w, yb + 2), BLANC_OEIL)
    if mode == "choc":                                                    # les yeux vides du choc : une pupille minuscule
        k.disque(cx + regard, (yt + yb) / 2, 1.2, 1.4, lambda x, y: PUPILLE)
    else:
        ix, iy = cx + regard * 1.3 + (0 if not loin else .6), (yt + yb) / 2 + (1.4 if mode == "bas" else .6)
        rx, ry = w * .38, min(hh * .48, h * .44)

        def iris(x, y):
            if ((x - ix) / rx) ** 2 + ((y - iy) / ry) ** 2 > 1 or not blanc(x, y):
                return None
            v = (y - iy + ry) / (2 * ry)
            return IRIS[min(4, int(v * 4.2))]
        k.zone(ix - rx - 1, iy - ry - 1, ix + rx + 1, iy + ry + 1, iris)
        k.disque(ix + .3, iy, rx * .42, ry * .5, lambda x, y: PUPILLE if blanc(x, y) else None)
        if mode == "brille":                                              # l'idée : un reflet en étoile
            etoile(k, round(ix + rx * .2), round(iy - ry * .3), 2.2)
            k.pt(ix - rx * .4, iy + ry * .45, LUMIERE)
        else:
            k.rect(ix + rx * .15, iy - ry * .6, 2 if not loin else 1, 2, LUMIERE)
            k.pt(ix - rx * .45, iy + ry * .4, alpha(LUMIERE, 220))
    # les cils : un trait épais sur le haut, qui s'envole au coin extérieur ; un trait fin dessous
    for i in range(int(w) + 3):
        x = cx - w / 2 - 1 + i
        d = (x - cx) / (w / 2 + 1)
        y = yt - .4 + (1 - d * d) * -.9 + (x - cx) * (.12 if mode != "rage" else .45) * -coin
        k.rect(x, y, 1, 2 if mode != "choc" else 1, TRAIT)
    k.trait(cx + coin * (w / 2 + .5), yt + .6, cx + coin * (w / 2 + 2.6), yt - 1.4, TRAIT)
    if mode != "choc":
        k.trait(cx + coin * w * .15, yb + .6, cx + coin * (w / 2 - .2), yb - .4, TRAIT)


def tete(k, te, ep, expr, regard, f):
    """La tête de trois quarts vers la télé : cheveux en épis et leur anneau de lumière, frange en mèches, grands yeux,
    petit nez, bouche selon l'expression, joues roses, casque cyan sur la tête."""
    hx, hy = te
    C = (hx - 1, hy - 3)
    os_(k, (hx - 3, hy + 13), (ep[0] + 1, ep[1] - 2), 5.2, 6, PEAU[4])     # le cou
    # --- l'arrière des cheveux : la masse, et ses épis
    epis = ((-160, 14, 7), (-138, 16, 7), (-116, 15, 7), (-94, 14, 7), (-72, 12, 6), (-50, 9, 5), (176, 14, 7), (152, 12, 6), (128, 9, 5))
    triangles = []
    for a, L, w in epis:
        u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        n = (-u[1], u[0])
        b = (C[0] + u[0] * 17, C[1] + u[1] * 17)
        ap = math.radians(a - 10)
        triangles.append([(b[0] + n[0] * w, b[1] + n[1] * w), (b[0] - n[0] * w, b[1] - n[1] * w),
                          (C[0] + math.cos(ap) * (17 + L), C[1] + math.sin(ap) * (17 + L))])
    masse = lambda x, y: math.hypot(x - C[0], y - C[1]) < 20.5 or any(dedans(tr, x, y) for tr in triangles)
    remplir(k, masse, (hx - 40, hy - 40, hx + 25, hy + 20), CHEVEUX[3])
    # --- le visage : crâne et mâchoire vers la droite
    machoire = [(hx - 9, hy + 5), (hx - 4, hy + 15), (hx + 5, hy + 21.5), (hx + 10, hy + 22.6), (hx + 15, hy + 19), (hx + 17.5, hy + 14),
                (hx + 18.6, hy + 12.6), (hx + 21, hy + 11.2), (hx + 18.6, hy + 7), (hx + 19.4, hy + 2), (hx + 18.5, hy - 4)]   # menton, nez
    joue = expr == "mache" and f % 2 == 0
    visage = lambda x, y: (math.hypot(x - hx, y - hy) < 18 or dedans(machoire, x, y) or (joue and math.hypot(x - hx - 16, y - hy - 15) < 3.6))
    remplir(k, visage, (hx - 20, hy - 20, hx + 24, hy + 24), PEAU[5])
    k.disque(hx - 7, hy + 6, 3.6, 5, lambda x, y: PEAU[5]); k.trait(hx - 7.6, hy + 3.4, hx - 6.4, hy + 8.4, PEAU[3])   # l'oreille
    # --- les yeux, les sourcils
    mode = {"jeu": "normal", "mache": "normal", "sac": "bas", "croque": "heureux", "choc": "choc", "surpris": "normal",
            "rage": "rage", "soupir": "mi", "lit": "bas", "eureka": "brille", "sourire": "heureux", "decide": "decide",
            "victoire": "heureux", "cligne": "ferme", "content": "normal"}[expr]
    oeil(k, hx + 5, hy + 6, 10, 13 if expr != "surpris" else 14.5, mode, regard)
    oeil(k, hx + 15.8, hy + 6, 5.4, 12 if expr != "surpris" else 13.5, mode, regard, loin=True)
    sourcil = {"rage": (1.6, -3.4), "decide": (.6, -2.4), "choc": (-1.2, 1.6), "soupir": (-.6, .8), "surpris": (-2.6, -.6),
               "eureka": (-2, -.2)}.get(expr, (-1, 0))
    for sx, w in ((hx + 5, 5), (hx + 15.8, 3)):
        k.trait(sx - w, hy - 4.6 + sourcil[0] * -.6 - (sourcil[1] if sx < hx + 10 else 0) * .5, sx + w * .8, hy - 4.6 + sourcil[0] * .6, CHEVEUX[1], 1)
    # --- le nez, la bouche, les joues
    k.pt(hx + 19.6, hy + 12, PEAU[3]); k.pt(hx + 18.6, hy + 12.4, PEAU[3])                     # l'ombre sous le nez
    mx, my = hx + 13, hy + 17
    if expr in ("choc", "surpris"):
        k.disque(mx, my + 1, 2.4 if expr == "surpris" else 3, 3.6 if expr == "surpris" else 4.6, lambda x, y: BOUCHE)
        k.disque(mx, my + 3.2, 1.8, 1.2, lambda x, y: LANGUE)
    elif expr == "rage":                                                  # dents serrées
        k.rect(mx - 4, my - 1, 8, 4, LUMIERE); k.trait(mx - 4, my + 1, mx + 3, my + 1, PEAU[2])
        for i in range(-3, 4, 2):
            k.pt(mx + i, my, PEAU[2]); k.pt(mx + i, my + 2, PEAU[2])
    elif expr in ("victoire", "eureka", "croque"):
        r = 3.6 if expr == "victoire" else 2.2
        k.zone(mx - r - 1, my - 1, mx + r + 1, my + r + 1, lambda x, y: (LANGUE if y > my + r * .45 else BOUCHE) if ((x - mx) / r) ** 2 + ((y - my + .6) / r) ** 2 <= 1 and y >= my - .6 else None)
        if expr == "victoire":
            k.rect(mx - 3, my - .6, 6, 1, LUMIERE)
    elif expr in ("sourire", "content", "decide"):
        k.trait(mx - 3, my - 1, mx - 1, my + .6, BOUCHE); k.trait(mx - 1, my + .6, mx + 2.4, my - .8, BOUCHE)
    elif expr == "soupir":
        k.trait(mx - 2, my + .6, mx + 2, my, BOUCHE)
    else:
        k.trait(mx - 2, my, mx + 1.4, my, BOUCHE)
    if expr in ("victoire", "eureka", "sourire", "croque", "content", "mache"):
        for cx in (hx + 3, hx + 15):
            for i in range(3):
                k.trait(cx - 2 + i * 2, hy + 13, cx - 1 + i * 2, hy + 11, alpha(ROSE, 200))
    # --- la frange : des mèches en pointe sur le front, et la masse du dessus
    trait_front = lambda x: hy - 15 + (x - hx) * .28
    meches = ((hx - 11, hx - 8, hy - 3, 4.6), (hx - 6, hx - 1.4, hy - .6, 4.8), (hx, hx + 4.6, hy - 3.4, 4.6), (hx + 5, hx + 9.4, hy - 1.2, 4.4),
              (hx + 10, hx + 14, hy - 4.6, 4), (hx + 14, hx + 18.4, hy - 3, 3.6), (hx + 17.6, hx + 22, hy - 7.6, 3))
    tri = [[(xt - w, trait_front(xt) - 1), (xt + w, trait_front(xt + w) - 1), (xp, yp)] for xt, xp, yp, w in meches]
    meche_cote = [(hx - 12, hy - 8), (hx - 6, hy - 8), (hx - 10, hy + 9)]
    dessus = lambda x, y: (math.hypot(x - C[0], y - C[1]) < 21 and y < trait_front(x)) or any(dedans(t_, x, y) for t_ in tri) or dedans(meche_cote, x, y)
    remplir(k, dessus, (hx - 25, hy - 26, hx + 24, hy + 16), CHEVEUX[4])
    for t_ in tri:                                                        # le creux entre deux mèches
        k.trait(t_[1][0] - 1, t_[1][1] + 1, t_[2][0], t_[2][1] - 1, CHEVEUX[2])
    k.zone(hx - 4, hy - 16, hx + 19, hy + 2, lambda x, y: alpha(PEAU[2], 120) if visage(x, y) and not dessus(x, y) and dessus(x, y - 2.5) else None)   # ombre de la frange

    def anneau(x, y):                                                     # l'anneau de lumière des cheveux d'anime
        d, a = math.hypot(x - C[0] + 2, y - C[1] + 1), math.degrees(math.atan2(y - C[1] + 1, x - C[0] + 2))
        if not (13.6 < d < 15.8 + 1.2 * math.sin(x * .9) and -156 < a < -40 and dessus(x, y)):
            return None
        return CHEVEUX[6] if int(x) % 5 < 2 else CHEVEUX[5] if int(x) % 5 < 4 else None   # des reflets mèche par mèche
    k.zone(hx - 20, hy - 22, hx + 16, hy - 2, anneau)
    # --- le casque, autour du cou : l'arceau derrière la nuque, l'écouteur sous le menton, sa diode
    cx, cy = entre(hx - 3, ep[0] + 1, .62), entre(hy + 13, ep[1] - 2, .62)
    for i in range(26):
        a = math.radians(90 + i * 6.5)
        k.disque(cx - 2 + math.cos(a) * 9, cy - 2 + math.sin(a) * 6, 1.8, 1.8, lambda xx, yy: CASQUE[3])
    volume(k, ovale(cx + 5, cy + 1, 5, 6.4), (cx - 1, cy - 7, cx + 11, cy + 9), CASQUE, 3, 22)
    k.disque(cx + 5.6, cy + 1, 2, 3, lambda x, y: CASQUE[6])
    k.halo(cx + 6, cy + 1, 7, CYAN[3], 110)
    # --- les signes du manga
    if expr == "choc":                                                    # les traits verticaux de la consternation
        k.zone(hx - 6, hy - 10, hx + 19, hy + 3, lambda x, y: alpha(TRISTE, 150) if visage(x, y) and int(x) % 2 == 0 and y < hy - 10 + 9 * (1 - abs(x - hx - 6) / 16) + 5 else None)
    if expr == "rage":                                                    # la veine de colère
        vx, vy = hx - 3, hy - 17
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):              # quatre coins qui se tournent le dos
            k.trait(vx + dx * 1.5, vy + dy * 5, vx + dx * 1.5, vy + dy * 1.5, hexa("#FF2A4A"), 2)
            k.trait(vx + dx * 1.5, vy + dy * 1.5, vx + dx * 5, vy + dy * 1.5, hexa("#FF2A4A"), 2)


# ================================================================ le corps
def buste(k, p):
    """Le sweat à capuche, en aplat lilas : la capuche froncée derrière le cou, la poche kangourou, les cordons blancs,
    l'étoile imprimée sur le cœur, le bord-côte."""
    ha, ep = p["ha"], p["ep"]
    ux, uy, L = unite(ha, ep)
    nx, ny = -uy, ux
    if nx < 0:
        nx, ny = -nx, -ny
    q = lambda a, b: (ha[0] + ux * a + nx * b, ha[1] + uy * a + ny * b)
    corps = [q(-3, -13), q(L * .5, -14), q(L - 2, -11), q(L + 3, -5), q(L + 3, 6), q(L - 3, 10), q(L * .55, 15.5), q(L * .2, 15), q(-3, 13)]
    remplir(k, lambda x, y: dedans(corps, x, y), boite_de(corps), SWEAT[5])
    k.disque(*q(L - 3, -9), 9, 7, lambda x, y: SWEAT[4])                  # la capuche
    k.trait(*q(L - 6, -12), *q(L + 1, -3), SWEAT[3])
    for a in range(0, int(L * .55), 1):                                   # la poche kangourou
        k.pt(*q(4 + a * .2, 14 - a * .35) if a < 14 else q(4 + a, 9.4), SWEAT[3])
    k.trait(*q(1.5, -13), *q(1.5, 14), SWEAT[3])                         # bord-côte
    for b in (3, 6):                                                      # cordons
        k.trait(*q(L, b), *q(L - 13, b + 1.5), LUMIERE); k.rect(*q(L - 14, b + 1.5), 2, 2, CHAUSSETTE[3])
    sx, sy = q(L * .62, 9)
    for i in range(5):                                                    # l'étoile rose imprimée
        a = math.radians(-90 + i * 72)
        k.trait(sx, sy, sx + math.cos(a) * 3.4, sy + math.sin(a) * 3.4, MAGENTA[3])
    k.pt(sx, sy, LUMIERE)


def jambe(k, ha, ge, ch, fond):
    """Pantalon de survêtement (et sa bande blanche), chaussette à rayure cyan, pied posé, orteils vers la télé."""
    c = JOGGING[3 if fond else 5]
    os_(k, ha, ge, 9.5, 7.4, c)
    os_(k, ge, ch, 7.2, 5.6, c)
    k.trait(ha[0], ha[1] - 7, ge[0], ge[1] - 6.6, CHAUSSETTE[4] if not fond else CHAUSSETTE[2])    # la bande sur la cuisse
    k.trait(ge[0] + 2, ge[1] - 5, ch[0] + 2.6, ch[1] - 4, CHAUSSETTE[4] if not fond else CHAUSSETTE[2])
    x, y = ch
    pied = [(x - 6, y - 3), (x - 4, y - 6), (x + 3, y - 4.6), (x + 12, y - 1), (x + 14, y + 2.6), (x + 12, y + 4.4), (x - 6, y + 4.4)]
    remplir(k, lambda a, b: dedans(pied, a, b), boite_de(pied), CHAUSSETTE[5 if not fond else 3])
    k.trait(x - 5, y - 4, x + 1, y - 3.4, CYAN[3]); k.trait(x - 6, y + 4, x + 13, y + 4, CHAUSSETTE[2])


def bras(k, ep, co, ma, fond):
    """La manche (et son poignet côtelé)."""
    c = SWEAT[3 if fond else 5]
    os_(k, ep, co, 6.4, 5.6, c)
    ux, uy, L = unite(co, ma)
    poignet = (ma[0] - ux * 4, ma[1] - uy * 4)
    os_(k, co, poignet, 5.6, 5, c)
    os_(k, (poignet[0] - ux * 3, poignet[1] - uy * 3), poignet, 5, 5, SWEAT[2 if fond else 4])
    vx, vy, _ = unite(ep, co)
    k.trait(co[0] - vx * 3 - 3, co[1] - vy * 3, co[0] + ux * 3, co[1] + uy * 3, SWEAT[3])   # le pli du coude


def chips_en_main(t, x, y, taille):
    """Une chips ondulée, entamée à mesure qu'il la croque."""
    if taille <= 0:
        return
    t.disque(x, y, 3.6 * taille, 2.8 * taille, lambda a, b: CHIPS[4] if (a + b) % 3 else CHIPS[3])
    t.pt(x - 1, y - 1, CHIPS[6])


def sachet(t, ouvert=True):
    """Le sachet de chips au sol : alu doré froissé, bandeau rouge à étoile, chips qui dépassent, miettes."""
    corps = [(188, 178), (185, 162), (189, 151), (198, 148), (209, 151), (215, 161), (213, 178)]
    volume(t, poly(corps), boite_de(corps), SACHET, 5, 26, ECRAN_LUMIERE, .5)
    for x0 in (192, 201, 208):                                            # plis de l'alu
        t.trait(x0, 154, x0 + 1, 176, SACHET[3])
    remplir(t, lambda x, y: 186 <= x <= 214 and 160 <= y <= 169 and dedans(corps, x, y), (185, 159, 215, 170), ETIQUETTE[4])
    t.rect(186, 160, 28, 1, ETIQUETTE[6]); t.rect(186, 169, 28, 1, ETIQUETTE[2])
    for i in range(5):
        a = math.radians(-90 + i * 72)
        t.trait(200, 164.5, 200 + math.cos(a) * 3.4, 164.5 + math.sin(a) * 3.4, OR[4])
    t.disque(199, 150, 9, 2.6, lambda x, y: SACHET[1])
    for cx, cy in ((195, 147), (200, 145), (205, 147.5)):                # les chips qui dépassent
        t.disque(cx, cy, 3.4, 2.6, lambda x, y: CHIPS[4] if (x + y) % 3 else CHIPS[3])
    for x, y in ((180, 177), (219, 176), (224, 177), (176, 176)):
        t.pt(x, y, CHIPS[3])


def poly(pts):
    return lambda x, y: dedans(pts, x, y)


def pouf(t):
    """Le pouf où il s'affale : un gros coussin rose, son assise et son dossier, coutures, reflet de la télé."""
    masse, assise = ovale(82, 140, 54, 38), ovale(104, 162, 70, 16)
    forme = lambda x, y: masse(x, y) or assise(x, y)
    volume(t, forme, (26, 100, 176, 180), POUF, 14, 12, ECRAN_LUMIERE, .45)
    for i in range(3):                                                    # les coutures du pouf
        t.zone(28, 100, 176, 178, lambda x, y, i=i: POUF[3] if abs(((x - 70) / (20 + i * 12)) ** 2 + ((y - 132) / (26 + i * 9)) ** 2 - 1) < .035 and forme(x, y) and y < 156 else None)


def decor(t):
    """Le tapis rond, le pouf, le sachet de chips et une canette."""
    volume(t, ovale(118, SOL + 1, 92, 6), (24, SOL - 6, 212, SOL + 8), TAPIS, 3, 0, None, haut=.5)
    t.zone(28, SOL - 5, 210, SOL + 7, lambda x, y: TAPIS[5] if abs(((x - 118) / 86) ** 2 + ((y - SOL - 1) / 4.6) ** 2 - 1) < .06 and int(x) % 3 else None)
    pouf(t)
    sachet(t)
    volume(t, *rect_v(222, 160, 230, 177, 2), rampe_hs("#19C9E6"), 3, 22)  # canette
    t.rect(222, 160, 9, 2, rampe_hs("#C4CCE4")[5]); t.rect(222, 167, 9, 3, MAGENTA[2])


# ================================================================ les poses
BASE = dict(ha=(100, 146), ge=(146, 128), ch=(166, 172))
POSES = {   # hanche, genou, cheville ; épaule, tête ; coude et main proches ; coude et main du fond
    "joue":      dict(BASE, ep=(108, 103), te=(119, 73), co=(122, 128), ma=(148, 116), co2=(116, 126), ma2=(142, 114)),
    "joue_b":    dict(BASE, ep=(108.5, 104), te=(120, 74.5), co=(123, 129), ma=(149, 117), co2=(117, 127), ma2=(143, 115)),
    "penche":    dict(BASE, ep=(114, 106), te=(128, 78), co=(128, 128), ma=(154, 114), co2=(122, 126), ma2=(148, 112)),
    "pose":      dict(BASE, ep=(110, 105), te=(122, 76), co=(122, 130), ma=(140, 132), co2=(116, 130), ma2=(134, 130)),
    "tend":      dict(BASE, ep=(114, 106), te=(127, 77), co=(146, 126), ma=(186, 146), co2=(116, 130), ma2=(134, 130)),
    "bouche":    dict(BASE, ep=(108, 103), te=(118, 72), co=(132, 116), ma=(134, 84), co2=(116, 130), ma2=(134, 130)),
    "choc":      dict(BASE, ep=(102, 101), te=(111, 68), co=(116, 130), ma=(138, 134), co2=(110, 128), ma2=(132, 132)),
    "rage_a":    dict(BASE, ep=(116, 107), te=(131, 80), co=(128, 124), ma=(153, 104), co2=(122, 122), ma2=(147, 102)),
    "rage_b":    dict(BASE, ep=(117, 106), te=(133, 79), co=(130, 122), ma=(157, 100), co2=(124, 120), ma2=(151, 98)),
    "affale":    dict(BASE, ep=(100, 102), te=(109, 71), co=(114, 128), ma=(136, 134), co2=(108, 128), ma2=(130, 132)),
    "tel":       dict(BASE, ep=(108, 103), te=(119, 75), co=(126, 122), ma=(146, 98), co2=(118, 120), ma2=(140, 96)),
    "tel_b":     dict(BASE, ep=(108, 104), te=(120, 76.4), co=(126, 123), ma=(146, 99), co2=(118, 121), ma2=(140, 97)),
    "eureka":    dict(BASE, ep=(106, 101), te=(117, 71), co=(138, 86), ma=(150, 60), co2=(118, 120), ma2=(140, 98)),
    "victoire":  dict(BASE, ep=(104, 101), te=(116, 70), co=(92, 82), ma=(96, 50), co2=(114, 124), ma2=(132, 124)),
    "victoire_b": dict(BASE, ep=(104, 100), te=(115, 68.5), co=(90, 79), ma=(94, 45), co2=(114, 123), ma2=(132, 122)),
}
CLES = {
    0: [(0, "joue"), (3, "joue_b"), (6, "penche"), (9, "joue_b"), (12, "joue")],
    1: [(0, "joue"), (2, "pose"), (4, "tend"), (6, "bouche"), (9, "bouche"), (12, "joue")],
    2: [(0, "joue"), (2, "choc"), (9, "choc"), (12, "joue")],
    3: [(0, "joue"), (2, "rage_a"), (3, "rage_b"), (4, "rage_a"), (5, "rage_b"), (6, "rage_a"), (8, "affale"), (12, "tel")],
    4: [(0, "tel"), (6, "tel_b"), (12, "tel")],
    5: [(0, "tel"), (3, "eureka"), (8, "eureka"), (12, "joue")],
    6: [(0, "joue"), (3, "penche"), (6, "joue_b"), (9, "penche"), (12, "joue")],
    7: [(0, "joue"), (3, "victoire"), (6, "victoire_b"), (9, "victoire"), (12, "victoire")],
    8: [(0, "victoire"), (3, "victoire_b"), (6, "victoire"), (9, "victoire_b"), (12, "victoire")],
}
VISAGE = {   # expression et regard (vers la télé : 1 ; vers le bas : 0) à chaque image
    0: ["jeu"] * 3 + ["mache"] * 4 + ["jeu"] * 2 + ["cligne"] + ["jeu"] * 2,
    1: ["jeu", "jeu", "sac", "sac", "jeu", "jeu", "croque", "croque", "croque", "mache", "content", "jeu"],
    2: ["jeu", "surpris"] + ["choc"] * 8 + ["soupir", "soupir"],
    3: ["surpris", "rage", "rage", "rage", "rage", "rage", "rage", "soupir", "soupir", "soupir", "lit", "lit"],
    4: ["lit"] * 7 + ["cligne"] + ["lit"] * 4,
    5: ["lit", "eureka", "eureka", "eureka", "eureka", "eureka", "eureka", "sourire", "sourire", "sourire", "decide", "decide"],
    6: ["decide"] * 6 + ["cligne"] + ["decide"] * 5,
    7: ["jeu", "surpris", "victoire"] + ["victoire"] * 9,
    8: ["victoire"] * 12,
}


def pose(e, f):
    cles = CLES[e]
    for (f0, a), (f1, b) in zip(cles, cles[1:]):
        if f0 <= f <= f1:
            k = doux((f - f0) / (f1 - f0)) if f1 > f0 else 0
            return {c: (entre(POSES[a][c][0], POSES[b][c][0], k), entre(POSES[a][c][1], POSES[b][c][1], k)) for c in POSES[a]}
    raise ValueError((e, f))


def objets(e, f):
    """Ce qu'il tient : la manette à deux mains, posée sur ses genoux, brandie ; une chips (et sa taille) ; le téléphone."""
    if e == 1:
        return {"manette2"} if f < 2 or f >= 10 else {"genoux", "chips"} if 4 <= f <= 8 else {"genoux"}
    if e == 2:
        return {"manette2"} if f < 2 or f >= 10 else {"genoux"}
    if e == 3:
        return {"manette2"} if f < 7 else {"genoux", "telephone"} if f >= 10 else {"genoux"}
    if e == 4:
        return {"genoux", "telephone"}
    if e == 5:
        return {"genoux", "telephone"} if f < 8 else {"genoux"} if f < 10 else {"manette2"}
    if e in (7, 8):
        return {"brandie"} if e == 8 or f >= 2 else {"manette2"}
    return {"manette2"}


# ================================================================ la scène
def pose_vraie(e, f):
    """La pose de l'image, avec le tremblement du dépit (le choc, la rage)."""
    p = pose(e, f)
    if e == 2 and 2 <= f <= 9 or e == 3 and 2 <= f <= 6:
        dx = (0, 1, 0, -1)[f % 4]
        p = {c: (x + (dx if c not in ("ha", "ge", "ch") else 0), y) for c, (x, y) in p.items()}
    return p


def scene(e, f):
    """Une image de la scène, notée étape par étape pour Pixelorama : décor, personnage, effets, reflet."""
    t, p = Fine(LJ, H), pose_vraie(e, f)
    expr, tient = VISAGE[e][f], objets(e, f)
    if e == 0 and f in (4, 5):                                            # il mâche en jouant
        expr = "mache"
    regard = 1 if expr not in ("sac", "lit") else 0
    decor(t)
    P.etape("décor", t)
    c = Fine(LJ, H)
    ge2, ch2 = (p["ge"][0] - 7, p["ge"][1] - 1), (p["ch"][0] - 11, p["ch"][1])
    piece(c, lambda k: jambe(k, p["ha"], ge2, ch2, True), (p["ha"], ge2, ch2))
    g2 = "serre" if "manette2" in tient else "tient" if "telephone" in tient else "pose"
    piece(c, lambda k: (bras(k, p["ep"], p["co2"], p["ma2"], True), F.main_tient(k, p["ma2"], p["co2"], g2, f, PEAU)), (p["ep"], p["co2"], p["ma2"]))
    piece(c, lambda k: buste(k, p), (p["ha"], p["ep"]), 26)
    piece(c, lambda k: jambe(k, p["ha"], p["ge"], p["ch"], False), (p["ha"], p["ge"], p["ch"]))
    if "genoux" in tient:
        g0 = (entre(p["ha"][0], p["ge"][0], .55), entre(p["ha"][1], p["ge"][1], .55) - 14)
        piece(c, lambda k: F.manette(k, g0, unite(p["ha"], p["ge"])[:2], f), (g0,), cel=False)
    piece(c, lambda k: tete(k, p["te"], p["ep"], expr, regard, f), (p["te"], p["ep"]), 34)
    if tient & {"manette2", "brandie"}:
        piece(c, lambda k: F.manette(k, p["ma"], unite(p["co"], p["ma"])[:2], f, joue="manette2" in tient), (p["ma"],), 26, cel=False)
    geste = ("index" if expr == "eureka" else "tape" if "manette2" in tient else "tient" if tient & {"brandie", "telephone", "chips"} else "pose")
    piece(c, lambda k: (bras(k, p["ep"], p["co"], p["ma"], False), F.main_tient(k, p["ma"], p["co"], geste, f, PEAU)), (p["ep"], p["co"], p["ma"]))
    t.coller(c)
    P.etape("personnage", t)
    effets(t, e, f, p, tient)
    P.etape("effets", t)
    t.reflet(SOL, H - SOL, f)
    return t


def effets(t, e, f, p, tient):
    hx, hy = p["te"]
    if "chips" in tient:                                                  # la chips, entamée bouchée après bouchée
        ux, uy, _ = unite(p["co"], p["ma"])
        chips_en_main(t, p["ma"][0] + ux * 4, p["ma"][1] + uy * 4 - 2, (1, 1, 1, .8, .55)[f - 4])
    if e == 1 and 6 <= f <= 9:                                            # il croque : des miettes
        for i in range(3):
            t.pt(hx + 20 + i * 3 + f, hy + 22 + (i * 5 + f * 3) % 10, CHIPS[4])
    if e == 2 and 3 <= f <= 9:                                            # le choc : la goutte de sueur
        t.disque(hx - 18, hy - 6, 2.8, 4, lambda x, y: hexa("#9FE4FF")); t.pt(hx - 19, hy - 8, LUMIERE)   # goutte de sueur
    if e == 3 and 2 <= f <= 6:                                            # la rage : la vapeur lui sort de la tête
        for i in range(3):
            r = 3 + i + (f % 2)
            t.disque(hx - 10 + i * 12, hy - 30 - (f - 2) * 2 - i * 2, r, r * .8, lambda x, y: alpha(LUMIERE, 190))
    if "telephone" in tient:
        mx, my = entre(p["ma"][0], p["ma2"][0], .5), entre(p["ma"][1], p["ma2"][1], .5) - 6
        if e == 5 and 1 <= f < 8:
            mx, my = p["ma2"][0] + 2, p["ma2"][1] - 8
        F.telephone(t, mx, my)
    if e == 4:
        bulle(t, min(1, (f + 1) / 4), (0, 0, 0, 0, 1, 1, 1, 2, 2, 3, 3, 3)[f], False, p)
    if e == 5:
        bulle(t, (1, 1, 1, 1, 1, 1, 1, 1, .7, .4, .15, 0)[f], 3, True, p)
        if 1 <= f < 8:
            ampoule(t, hx - 6, hy - 40, f)
    if e in (7, 8) and (e == 8 or f >= 3):                                # la victoire : des étincelles, pas de confettis
        for i, (dx, dy) in enumerate(((-26, -18), (24, -30), (-14, -40), (30, -6), (-32, 6))):
            r = 2 + (f + i) % 3
            etoile(t, round(hx + dx), round(hy + dy - (f % 2)), r, (OR[4], CYAN[4], MAGENTA[4], LUMIERE, OR[4])[i])


def bulle(t, k, etapes, coche, p):
    """La bulle de MyGamingTips sort du téléphone : le logo, puis l'astuce en trois cases (le buisson et son levier,
    l'escalier qui monte, le coffre), puis une coche verte."""
    if k <= 0:
        return
    x0, y0, x1, y1 = 150, 2, 296, 68
    ax, ay = entre(p["ma"][0], p["ma2"][0], .5), entre(p["ma"][1], p["ma2"][1], .5) - 14
    bx0, by0, bx1, by1 = entre(ax, x0, k), entre(ay, y0, k), entre(ax, x1, k), entre(ay, y1, k)
    t.halo((bx0 + bx1) / 2, (by0 + by1) / 2, max(10, (bx1 - bx0) * .6), CYAN[2], 70)
    t.poly([(entre(ax, 158, k), by1 - 1), (entre(ax, 172, k), by1 - 1), (ax, ay)], lambda x, y: CYAN[2])
    F.pave(t, bx0, by0, bx1, by1, 6 * k + 1, lambda x, y: CYAN[2])
    F.pave(t, bx0 + 2, by0 + 2, bx1 - 2, by1 - 2, 6 * k, lambda x, y: hexa("#140A30"))
    if k < 1:
        return
    lh, px = F.logo_textuel(130)
    for j in range(lh):
        for i in range(130):
            if px[j * 130 + i][3]:
                t.pt(x0 + 8 + i, y0 + 6 + j, px[j * 130 + i])
    yc = y0 + 6
    cases = ((x0 + 6, "buisson"), (x0 + 52, "escalier"), (x0 + 98, "coffre"))
    for n, (cx, quoi) in enumerate(cases[:etapes]):
        F.pave(t, cx, yc + 28, cx + 40, yc + 54, 3, lambda x, y: hexa("#24154F"))
        if quoi == "buisson":
            for dx, dy, r in ((10, 46, 6), (17, 43, 7), (24, 46, 6)):
                t.disque(cx + dx, yc + dy, r, r * .8, lambda x, y: F.ton(F.G_HERBE, .55 + .2 * (dy < 45), x, y))
            t.trait(cx + 28, yc + 49, cx + 34, yc + 38, F.G_PIERRE[3], 2); t.disque(cx + 34, yc + 37, 2.4, 2.4, lambda x, y: MAGENTA[2])
            t.trait(cx + 30, yc + 34, cx + 36, yc + 34, OR[3]); t.trait(cx + 36, yc + 34, cx + 33, yc + 31, OR[3])
        elif quoi == "escalier":
            for s in range(3):
                t.rect(cx + 6 + s * 9, yc + 50 - (s + 1) * 6, 9, (s + 1) * 6, F.G_PIERRE[2]); t.rect(cx + 6 + s * 9, yc + 50 - (s + 1) * 6, 9, 1, F.G_PIERRE[3])
            t.trait(cx + 8, yc + 36, cx + 8, yc + 30, OR[3]); t.trait(cx + 6, yc + 32, cx + 8, yc + 30, OR[3]); t.trait(cx + 10, yc + 32, cx + 8, yc + 30, OR[3])
        else:
            t.rect(cx + 12, yc + 40, 16, 10, F.G_BOIS[2]); t.rect(cx + 12, yc + 36, 16, 4, F.G_BOIS[3]); t.rect(cx + 18, yc + 40, 4, 4, OR[3])
            t.halo(cx + 20, yc + 38, 14, OR[3], 110)
        if n < 2 and n + 1 < etapes:
            t.trait(cx + 42, yc + 41, cx + 50, yc + 41, LUMIERE); t.trait(cx + 47, yc + 38, cx + 50, yc + 41, LUMIERE); t.trait(cx + 47, yc + 44, cx + 50, yc + 41, LUMIERE)
    if coche:
        t.disque(x1 - 6, y0 + 5, 6.5, 6.5, lambda x, y: VERT[2]); t.trait(x1 - 10, y0 + 5, x1 - 7, y0 + 8, LUMIERE, 2); t.trait(x1 - 7, y0 + 8, x1 - 3, y0 + 1, LUMIERE, 2)


def ampoule(t, ix, iy, f):
    """L'ampoule de l'idée, qui s'allume au-dessus de sa tête."""
    t.halo(ix, iy, 22, OR[3], 170)
    for a in range(0, 360, 45):
        co, si = math.cos(math.radians(a)), math.sin(math.radians(a))
        t.trait(ix + co * 10, iy + si * 10, ix + co * (14 + f % 2 * 2), iy + si * (14 + f % 2 * 2), OR[4], 2)
    volume(t, ovale(ix, iy, 6, 6.6), (ix - 7, iy - 8, ix + 7, iy + 8), rampe_hs("#FFD84A"), 4, 26)
    t.rect(ix - 3, iy + 6, 6, 4, F.BLANC[2]); t.rect(ix - 3, iy + 7, 6, 1, F.BLANC[1])


# ================================================================ la fin : le logo, puis le fondu
def joueur(e, f):
    """L'image f de l'état e. 9 : le logo apparaît sur la dernière pose de la victoire ; 10 : il reste ; 11 : il
    s'efface sur la première image de la partie (la boucle repart sur une scène propre)."""
    if e < 9:
        t = scene(e, f)
    else:
        t = scene(8, NJ - 1) if e < 11 else scene(0, 0)
    P.etape("reflet au sol", t)
    k = (.5 if f == 0 else 1) if e == 9 else 1 if e == 10 else 1 - (f // 3) / 3 if e == 11 else 0   # fondus en paliers, comme la télé
    F.voile_logo(t, 0, k)
    return t


# ================================================================ ce qu'il dit, dans la langue du site
# Le client : « dans la petite bulle du personnage, cela doit correspondre à la langue du site : Mince, Zut en
# français, Damn, Come on en anglais ». Chaque langue a sa planche de bulles (final-bulles-<langue>.webp), de la même
# grille que final-joueur.webp et transparente ailleurs : le CSS la pose par-dessus le joueur, selon l'attribut lang.
LANGUES = ("fr", "en", "de", "es", "it", "pt", "ru", "ar", "hi", "ja", "ko", "zh")
REPLIQUES = {   # il croque, le choc, la rage, la victoire
    "fr": ("Miam !", "Mince !", "Zut !", "Ouais !"),
    "en": ("Yum!", "Damn!", "Come on!", "Yes!"),
    "de": ("Mmh!", "Mist!", "Na komm!", "Jawohl!"),
    "es": ("¡Ñam!", "¡Rayos!", "¡Vamos!", "¡Sí!"),
    "it": ("Gnam!", "Accidenti!", "Dai!", "Sì!"),
    "pt": ("Nham!", "Droga!", "Qual é!", "Isso!"),
    "ru": ("Ням!", "Блин!", "Ну же!", "Да!"),
    "ar": ("!لذيذ", "!تبًا", "!هيا", "!نعم"),            # le « ! » en tête : drawtext l'écrit à gauche, comme on le lit en arabe
    "hi": ("वाह!", "धत्!", "चलो भी!", "हाँ!"),
    "ja": ("ポリポリ", "ガーン", "もう〜!", "やった!"),
    "ko": ("냠냠!", "이런!", "제발!", "아싸!"),
    "zh": ("好吃!", "糟了!", "拜托!", "耶!"),
}
POLICES = {"ar": "segoeuib.ttf", "hi": "NIRMALAB.TTF", "ja": "YuGothB.ttc", "ko": "malgunbd.ttf", "zh": "msyhbd.ttc"}   # sinon Segoe UI Black
ENCRES = (hexa("#C2620E"), TRISTE, hexa("#D81E3C"), hexa("#C2187A"))


@lru_cache(None)
def texte_net(mot, langue, taille=14):
    """Le mot écrit par la police système de sa langue (ffmpeg drawtext, mise en forme HarfBuzz : l'arabe se lie, le
    devanagari s'assemble), puis seuillé : un texte au pixel net. Renvoie (largeur, hauteur, pixels encrés)."""
    police = "C\\:/Windows/Fonts/" + POLICES.get(langue, "seguibl.ttf")
    with tempfile.TemporaryDirectory() as d:
        fichier = Path(d) / "mot.txt"
        fichier.write_text(mot, encoding="utf-8")
        nom = str(fichier).replace("\\", "/").replace(":", "\\:")
        L, Hh = 260, taille * 3
        brut = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=black@0:s={L}x{Hh},format=rgba",
                               "-vf", f"drawtext=fontfile='{police}':textfile='{nom}':fontsize={taille}:fontcolor=white:x=6:y=6:text_shaping=1",
                               "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgba", "-"], capture_output=True, check=True).stdout
    assert len(brut) == L * Hh * 4, (mot, langue)
    encre = {(i % L, i // L) for i in range(L * Hh) if brut[i * 4 + 3] >= 120}
    assert encre, (mot, langue, "rien n'a été écrit : police absente ?")
    x0, y0 = min(x for x, y in encre), min(y for x, y in encre)
    return (max(x for x, y in encre) - x0 + 1, max(y for x, y in encre) - y0 + 1, frozenset((x - x0, y - y0) for x, y in encre))


def bulle_parole(t, cx, cy, pointe, mot, langue, encre):
    """Une bulle de bande dessinée : blanche, cerclée, sa pointe vers la bouche, le mot au milieu."""
    w, h, encres = texte_net(mot, langue)
    x0, y0, x1, y1 = cx - w / 2 - 6, cy - h / 2 - 5, cx + w / 2 + 6, cy + h / 2 + 5
    b = Fine(LJ, H)
    F.pave(b, x0, y0, x1, y1, 6, lambda x, y: LUMIERE)
    bx = min(max(pointe[0], x0 + 8), x1 - 8)
    b.poly([(bx - 4, y1 - 1), (bx + 4, y1 - 1), pointe], lambda x, y: LUMIERE)
    b.contour(TRAIT)
    for x, y in encres:
        b.pt(round(cx - w / 2) + x, round(cy - h / 2) + y, encre)
    t.coller(b)


def bulles(e, f, langue):
    """La planche de bulles d'une langue : le même découpage que le joueur, vide sauf quand il parle."""
    t = Fine(LJ, H)
    if e > 8:
        return t
    hx, hy = pose_vraie(e, f)["te"]
    replique = (0 if e == 1 and 6 <= f <= 9 else 1 if e == 2 and 3 <= f <= 9 else 2 if e == 3 and 2 <= f <= 6
                else 3 if e == 8 or e == 7 and f >= 3 else None)
    if replique is None:
        return t
    a_droite = replique in (0, 3)                                         # la victoire : son poing est levé à gauche
    saut = -2 if (e, f) in ((1, 6), (2, 3), (3, 2), (7, 3)) else 0       # la bulle surgit
    cx, cy = (hx + 56, hy - 44 + saut) if a_droite else (hx - 52, hy - 44 + saut)
    bulle_parole(t, cx, cy, (hx + 14, hy - 18) if a_droite else (hx - 12, hy - 20), REPLIQUES[langue][replique], langue, ENCRES[replique])
    return t
