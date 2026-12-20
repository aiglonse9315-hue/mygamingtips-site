# -*- coding: utf-8 -*-
"""
Le final du fond de page de l'essai « A+ » (?variante=d) : un joueur style manga, affalé dans un pouf devant sa télé,
joue en grignotant des chips. Il tombe deux fois dans le gouffre de son jeu (le choc, puis la rage), consulte
MyGamingTips sur son téléphone : l'astuce s'affiche dans une bulle (un levier caché derrière le buisson fait monter un
escalier), l'idée s'allume. Il passe, ouvre le coffre : « CLEAR ! », confettis et feu d'artifice dans le jeu, il fête sa
victoire. Puis le logo de MyGamingTips reste cinq secondes sur un voile de nuit et s'efface sur la scène de départ.

    python generer_final.py        (ffmpeg et Pixelorama requis)

Deux planches dans assets/pixel-hd/, une RANGÉE PAR ÉTAT, N images par rangée (le joueur : generer_manga.py, ETATS ;
la télé : ETATS_ECRAN ci-dessous). SEQUENCE donne la boucle tour par tour ; le générateur en réécrit les @keyframes
va-joueur-etat et va-ecran-etat de css/variante-a.css. Les deux planches se touchent à l'écran (joueur à gauche, télé
à droite) : même hauteur, même sol. Le jeu est peint deux fois plus gros que la scène (un pixel du jeu = 2×2 pixels
réels) : c'est un jeu dans le dessin. Dessins originaux.
"""
import colorsys
import math
import re
import subprocess
from functools import lru_cache
from pathlib import Path

import generer_pixelart as g
import pixelorama as P
from generer_pixelart import LUMIERE, NUIT, alpha, hexa, melange

SORTIE = Path(__file__).parent / "assets" / "pixel-hd"
N, H, SOL = 8, 200, 178                    # images par état, hauteur d'une image, ligne de sol
ETATS_JOUEUR = ("0 joue", "1 rate", "2 rate encore, prend son téléphone", "3 ouvre MyGamingTips", "4 lit l'astuce",
                "5 a trouvé", "6 bondit de joie", "7 fête", "8 se rassoit")
ETATS_ECRAN = ("0 essai", "1 chute", "2 bloqué", "3 le levier, l'escalier monte", "4 la montée", "5 le coffre, CLEAR",
               "6 feu d'artifice", "7 le logo apparaît", "8 le logo", "9 fondu vers le début")
# La boucle du final, tour par tour (un tour = 1,1 s, var(--tour) du CSS) : (état du joueur, état de la télé). Le
# générateur en réécrit les @keyframes va-joueur-etat et va-ecran-etat de css/variante-a.css.
SEQUENCE = ((0, 0), (1, 0), (2, 1), (0, 0), (3, 1), (4, 2), (5, 2), (6, 3), (6, 4), (7, 5), (8, 6),
            (9, 7), (10, 8), (10, 8), (10, 8), (10, 8), (11, 9))
LJ, LE = 300, 330                          # largeur d'une image : joueur, écran
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def gamme(*teintes):
    return [hexa(c) for c in teintes]


PEAU = gamme("#5A2C1E", "#8A4A30", "#B86E48", "#DE9A6C", "#F5C49A", "#FFE2C4")
CHEVEUX = gamme("#120A14", "#24141E", "#3A2230", "#583448", "#7A4E66")
SWEAT = gamme("#4A1206", "#8A2410", "#D2461C", "#FF6B2E", "#FF9A5C", "#FFC9A0")
JEAN = gamme("#121A36", "#1E2C58", "#2D4384", "#4563AE", "#6F8FD0", "#A3BDEB")
BLANC = gamme("#3A3F5C", "#6E7494", "#A8AECB", "#D8DDF0", "#F6F8FF")
FAUTEUIL = gamme("#0B0A16", "#16142A", "#24203F", "#353058", "#4C4778")
MAGENTA = gamme("#5C0A34", "#A8165C", "#FF2D95", "#FF7AB8", "#FFC2DD")
CYAN = gamme("#04384A", "#077A96", "#00D8F5", "#7CEFFF", "#D2FAFF")
VIOLET = gamme("#1E0B44", "#3D1784", "#8A2BE2", "#B783F5", "#E2CCFF")
VERT = gamme("#0B4A10", "#168A1E", "#35E81C", "#8CF57A", "#D4FFC8")
BOIS = gamme("#1A1024", "#2A1A3A", "#3E2A56", "#584078", "#7A5EA0")
OR = gamme("#5A3A06", "#A8700C", "#F0B41C", "#FFD84A", "#FFF2B0")
ECRAN_LUMIERE = hexa("#8FD8FF")            # la lumière du jeu sur le joueur


def ton(gm, v, x, y):
    """Teinte d'une gamme pour une clarté v (0 sombre, 1 clair), tramée à la main (matrice de Bayer)."""
    n = len(gm) - 1
    return gm[max(0, min(n, int(v * n + (BAYER[int(y) % 4][int(x) % 4] + .5) / 16)))]


def grain(x, y, s=0):
    """Bruit stable (0..1) : il dépend du pixel et d'une graine, jamais de l'image."""
    n = (int(x) * 374761393 + int(y) * 668265263 + s * 362437) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535


def entre(a, b, k):
    return a + (b - a) * k


def doux(k):
    k = max(0., min(1., k))
    return k * k * (3 - 2 * k)


class Fine(g.Toile):
    """La toile de generer_pixelart, au pixel réel, avec ce qu'il faut pour assembler des calques."""

    def pt(self, x, y, c):
        """Transparences ramenées à cinq paliers tramés : le rendu des consoles 32 bits, et des planches plus légères."""
        if 0 < c[3] < 255:
            x, y = int(round(x)), int(round(y))
            c = c[:3] + (int(c[3] / 51 + (BAYER[y % 4][x % 4] + .5) / 16) * 51,)
        super().pt(x, y, c)

    def zone(self, x0, y0, x1, y1, teinte):
        for y in range(max(0, int(y0)), min(self.h, int(y1) + 1)):
            for x in range(max(0, int(x0)), min(self.l, int(x1) + 1)):
                c = teinte(x, y)
                if c:
                    self.pt(x, y, c)

    def disque(self, cx, cy, rx, ry, teinte):
        self.zone(cx - rx, cy - ry, cx + rx, cy + ry,
                  lambda x, y: teinte(x, y) if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 else None)

    def halo(self, cx, cy, r, c, force):
        def teinte(x, y):
            d = math.hypot(x - cx, y - cy) / r
            return alpha(c, round(force * (1 - d) ** 2)) if d < 1 else None
        self.zone(cx - r, cy - r, cx + r, cy + r, teinte)

    def contour(self, c=NUIT, boite=None):
        """Liseré sombre autour de ce qui est opaque ; un liseré déjà posé n'en reçoit pas un second."""
        p, (x0, y0, x1, y1) = self.p, boite or (0, 0, self.l - 1, self.h - 1)
        bord = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if p[y][x][3] < 40 and any(
            0 <= x + dx < self.l and 0 <= y + dy < self.h and p[y + dy][x + dx][3] > 200 and p[y + dy][x + dx] != c
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        for x, y in bord:
            p[y][x] = c
        return self

    def coller(self, src, dx=0, dy=0, boite=None):
        x0, y0, x1, y1 = boite or (0, 0, src.l - 1, src.h - 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                c = src.p[y][x]
                if c[3]:
                    self.pt(x + dx, y + dy, c)


def membre(t, a, b, r0, r1, gm, v0=.6):
    """Bras, jambe ou buste : un fuseau arrondi de a à b, épais de r0 puis r1, éclairé d'en haut."""
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    n2, m = dx * dx + dy * dy or 1, max(r0, r1) + 1

    def teinte(x, y):
        k = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / n2))
        ex, ey, rr = x - ax - dx * k, y - ay - dy * k, r0 + (r1 - r0) * k
        if ex * ex + ey * ey > rr * rr:
            return None
        return ton(gm, v0 - .42 * (ex * .45 + ey * .9) / rr, x, y)
    t.zone(min(ax, bx) - m, min(ay, by) - m, max(ax, bx) + m, max(ay, by) + m, teinte)


def pave(t, x0, y0, x1, y1, r, teinte):
    """Rectangle aux coins arrondis de rayon r."""
    def dedans(x, y):
        cx, cy = min(max(x, x0 + r), x1 - r), min(max(y, y0 + r), y1 - r)
        return teinte(x, y) if (x - cx) ** 2 + (y - cy) ** 2 <= r * r else None
    t.zone(x0, y0, x1, y1, dedans)


POLICE = {   # 3×5 (M : 5 de large, N : 4), une chaîne par ligne
    "A": ("010", "101", "111", "101", "101"), "C": ("111", "100", "100", "100", "111"), "E": ("111", "100", "110", "100", "111"),
    "G": ("111", "100", "101", "101", "111"), "I": ("111", "010", "010", "010", "111"), "L": ("100", "100", "100", "100", "111"),
    "M": ("10001", "11011", "10101", "10001", "10001"), "N": ("1001", "1101", "1011", "1001", "1001"),
    "P": ("110", "101", "110", "100", "100"), "R": ("110", "101", "110", "101", "101"), "S": ("111", "100", "111", "001", "111"),
    "T": ("111", "010", "010", "010", "010"), "Y": ("101", "101", "010", "010", "010"), "!": ("1", "1", "1", "0", "1"),
    "?": ("111", "001", "011", "000", "010"), "#": ("01010", "11111", "01010", "11111", "01010"), "@": ("111", "101", "111", "100", "111"),
}


def largeur(s, cel):
    return (sum(len(POLICE[ch][0]) + 1 for ch in s) - 1) * cel


def texte(t, x, y, s, couleur, cel=2):
    """Texte en pixels pleins (cel × cel par case) ; `couleur(i)` donne la couleur de la lettre i."""
    for i, ch in enumerate(s):
        for j, ligne in enumerate(POLICE[ch]):
            for k, b in enumerate(ligne):
                if b == "1":
                    t.rect(x + k * cel, y + j * cel, cel, cel, couleur(i))
        x += (len(POLICE[ch][0]) + 1) * cel


# ================================================================ le jeu, dans l'écran (en pixels du jeu)
GW, GH = 145, 65                           # l'écran : 290×130 pixels réels
SOLG, CORNICHE, BORD, FALAISE = 46, 30, 58, 96   # sol de gauche, corniche de droite, bord du gouffre, pied de la falaise
DEPART, BUISSON, COFFRE = 12, 33, 124
G_CIEL = gamme("#3A6FF0", "#4C92F7", "#67B5FB", "#8ED4FF", "#BDEBFF")
G_COLLINE = gamme("#2E9E8A", "#46C2A0")
G_HERBE = gamme("#1D6B28", "#2FA83C", "#5FDB4A", "#A8FF6E")
G_TERRE = gamme("#3A1C12", "#6A3420", "#94522E", "#BF7A44")
G_PIERRE = gamme("#262A48", "#444C7C", "#6C78B0", "#A6B4E6")
G_BOIS = gamme("#3A1A0C", "#6E3416", "#A85A24", "#D88A3C")
G_SOMBRE = hexa("#160C28")


def decor(j, e, f, marches, coffre):
    """Le niveau : ciel, soleil, nuages, collines, sol de gauche, gouffre à pointes, corniche, buisson, coffre."""
    for y in range(GH):
        for x in range(GW):
            j.p[y][x] = ton(G_CIEL, 1 - y / 44, x, y)
    j.ellipse(124, 9, 5, 5, OR[3]); j.ellipse(123, 8, 3, 3, OR[4])
    for cx, cy, k in ((22, 10, 1), (70, 6, .8), (100, 17, .7)):          # nuages
        for dx, dy, r in ((-5, 1, 3), (-1, -1, 4), (4, 0, 3.4), (8, 1.4, 2.4)):
            j.ellipse(cx + dx * k, cy + dy * k, r * k, r * k * .8, hexa("#FFFFFF"))
        j.rect(cx - 7 * k, cy + 1.6 * k, 16 * k, 1, hexa("#DCEBFF"))
    for x in range(GW):                                                   # collines lointaines
        h = 36 - 6 * math.sin(x * .07 + 1) - 3 * math.sin(x * .19)
        for y in range(int(h), GH):
            j.p[y][x] = G_COLLINE[1 if y < h + 2 else 0]
    for y in range(SOLG, GH):                                             # gouffre : il s'enfonce dans le noir
        for x in range(BORD, FALAISE):
            j.p[y][x] = melange(G_SOMBRE, hexa("#3A2A6A"), max(0, 1 - (y - SOLG) / 12))
    for k in range(BORD + 1, FALAISE - 2, 4):                             # pointes au fond
        for d in range(4):
            j.rect(k + d * .5, GH - 1 - d * 1.6, 3 - d, 2, G_PIERRE[3 if d == 3 else 2 if d else 1])

    def terrain(x0, x1, haut):
        for y in range(haut, GH):
            for x in range(x0, x1):
                if y < haut + 2:
                    j.p[y][x] = G_HERBE[3 if y == haut and x % 5 else 2]
                elif y == haut + 2:
                    j.p[y][x] = G_HERBE[1] if (x * 7) % 3 else G_TERRE[3]
                else:
                    j.p[y][x] = G_TERRE[3 if grain(x, y, 4) > .86 else 1 if grain(x // 2, y // 2, 5) > .72 else 2]
        for x in range(x0 + 2, x1 - 1, 6):                                # touffes
            j.pt(x, haut - 1, G_HERBE[2]); j.pt(x + 1, haut - 2, G_HERBE[3])
    terrain(0, BORD, SOLG)
    terrain(FALAISE, GW, CORNICHE)
    for y in range(CORNICHE + 3, GH):                                     # arête de la falaise
        j.pt(FALAISE, y, G_TERRE[0])
    for i in range(4):                                                    # l'escalier qui monte du gouffre
        k = doux(marches * 1.8 - i * .26) if marches else 0
        if k:
            haut = round(entre(GH + 2, SOLG - 2 - i * 4, k))
            x0 = int(BORD + i * 9.5)                                      # en pixels entiers : un demi-pixel rayait les blocs
            l = int(BORD + (i + 1) * 9.5) - x0
            j.rect(x0, haut, l, GH - haut, G_PIERRE[2])
            j.rect(x0, haut, l, 1, G_PIERRE[3])
            for y in range(haut + 4, GH, 4):
                j.rect(x0, y, l, 1, G_PIERRE[1]); j.pt(x0 + (3 if (y // 4) % 2 else 6), y + 1, G_PIERRE[1]); j.pt(x0 + (3 if (y // 4) % 2 else 6), y + 2, G_PIERRE[1])
            j.rect(x0 + l - 1, haut, 1, GH - haut, G_PIERRE[0])
    if coffre is not None:                                                # le coffre sur la corniche
        x, y = COFFRE, CORNICHE
        j.rect(x - 5, y - 6, 11, 6, G_BOIS[2]); j.rect(x - 5, y - 6, 11, 1, G_BOIS[3]); j.rect(x - 5, y - 1, 11, 1, G_BOIS[0])
        j.rect(x - 5, y - 6, 1, 6, OR[2]); j.rect(x + 5, y - 6, 1, 6, OR[2])
        if coffre == 0:                                                   # fermé : couvercle bombé, serrure
            j.rect(x - 5, y - 9, 11, 3, G_BOIS[3]); j.rect(x - 4, y - 10, 9, 1, G_BOIS[3]); j.rect(x - 5, y - 7, 11, 1, OR[2])
            j.rect(x - 1, y - 7, 2, 3, OR[3]); j.pt(x, y - 5, G_SOMBRE)
        else:                                                             # ouvert : couvercle relevé, or qui brille
            j.rect(x - 5, y - 13, 11, 3, G_BOIS[1]); j.rect(x - 5, y - 10, 11, 1, OR[2])
            j.rect(x - 4, y - 7, 9, 1, OR[3]); j.pt(x - 2, y - 8, OR[4]); j.pt(x + 1, y - 8, OR[3]); j.pt(x + 3, y - 8, OR[4])


BUISSON_SOMBRE = gamme("#0B2E12", "#14491C", "#1F6A28", "#3E9A3A")


def buisson(j):
    """Le buisson, plus sombre que l'herbe pour se détacher du sol (le client le voyait mal) : un liseré vert nuit, des
    feuilles en deux tons, quelques reflets, deux baies."""
    boules = ((-5, -3, 4), (0, -5, 5), (5, -3, 4), (-2, -1, 4), (3, -1, 4))
    for dx, dy, r in boules:                                              # le liseré
        j.ellipse(BUISSON + dx, SOLG + dy, r + 1, r * .9 + 1, BUISSON_SOMBRE[0])
    for dx, dy, r in boules:
        j.ellipse(BUISSON + dx, SOLG + dy, r, r * .9, BUISSON_SOMBRE[2])
    for dx, dy, r in boules:                                              # l'ombre en bas de chaque touffe
        j.ellipse(BUISSON + dx + 1, SOLG + dy + 1.4, r * .7, r * .5, BUISSON_SOMBRE[1])
    for dx, dy in ((-5, -5), (0, -8), (5, -5), (-2, -3), (3, -3)):
        j.pt(BUISSON + dx, SOLG + dy, BUISSON_SOMBRE[3]); j.pt(BUISSON + dx + 1, SOLG + dy - 1, BUISSON_SOMBRE[3])
    j.pt(BUISSON - 3, SOLG - 2, MAGENTA[2]); j.pt(BUISSON + 4, SOLG - 6, MAGENTA[2])         # baies


def levier(j, tire):
    """Le levier caché dans le buisson : un socle de pierre, une tige de métal, un pommeau rouge ; tiré, il bascule."""
    x = BUISSON + 4
    j.rect(x - 2, SOLG - 3, 6, 3, G_PIERRE[1]); j.rect(x - 2, SOLG - 3, 6, 1, G_PIERRE[3]); j.rect(x - 3, SOLG - 1, 8, 1, G_SOMBRE)
    bx, by = (x + 6, SOLG - 8) if tire else (x - 3, SOLG - 9)
    j.trait(x + 1, SOLG - 3, bx, by, G_SOMBRE); j.trait(x + 1, SOLG - 4, bx, by - 1, G_PIERRE[3])
    j.ellipse(bx, by - 1, 2, 2, G_SOMBRE); j.ellipse(bx, by - 1, 1.4, 1.4, hexa("#E8304A")); j.pt(bx - .6, by - 1.6, hexa("#FFC2CC"))


def heros(pose, f):
    """Le héros du jeu, de profil vers la droite : casque cyan à visière, tunique magenta, écharpe jaune. Pieds en (7, 14)."""
    s, x, y = g.Toile(16, 17), 7, 15
    jambes = {"course": (((3, 0), (-2, 0)), ((1, -1), (0, 0)), ((-2, 0), (3, 0)), ((0, 0), (1, -1)))[f % 4],
              "saut": ((2, -1), (-2, -2)), "chute": ((1, 0), (-1, -1)), "tire": ((3, 0), (-3, 0)),
              "joie": ((1, -1), (-1, -1)) if f % 2 else ((1, 0), (-1, 0))}.get(pose, ((1, 0), (-1, 0)))
    bras = {"course": ((2, -5) if f % 2 else (-2, -6)), "saut": (3, -10), "chute": (2, -11), "tire": (4, -6),
            "joie": (2, -12), "tape": (1, -5)}.get(pose, (1, -5))
    leve = -1 if pose == "joie" and f % 2 else 0
    y += leve
    for (dx, dy), c in zip(jambes, (hexa("#2A1E58"), hexa("#3E2C7A"))):   # la jambe du fond, puis la proche
        s.trait(x, y - 4, x + dx, y - 1 + dy, c); s.pt(x + dx + 1, y - 1 + dy, hexa("#2A1E58"))
    if pose == "tape" and f % 2:
        s.pt(x + 2, y - 2, hexa("#3E2C7A"))
    s.rect(x - 2, y - 8, 5, 4, MAGENTA[2]); s.rect(x - 2, y - 8, 5, 1, MAGENTA[3]); s.rect(x - 2, y - 5, 5, 1, MAGENTA[1])
    s.pt(x, y - 5, OR[3])                                                 # boucle de ceinture
    vague = (f + (pose == "course")) % 2
    for k, (dx, dy) in enumerate(((-2, -8), (-3, -8 + vague), (-4, -7 + vague), (-5, -7))):   # écharpe au vent
        s.pt(x + dx, y + dy, OR[3] if k < 2 else OR[2])
    s.trait(x + 1, y - 7, x + bras[0], y + bras[1], hexa("#FFFFFF"))      # bras proche, gant blanc
    if pose == "chute" or pose == "joie":
        s.trait(x - 1, y - 7, x - bras[0] + 1, y + bras[1], hexa("#E6E6FF"))
    s.ellipse(x, y - 11, 3, 3, CYAN[2]); s.pt(x - 1, y - 13, CYAN[4]); s.pt(x - 2, y - 12, CYAN[3])   # casque
    s.rect(x + 1, y - 11, 3, 2, hexa("#12305A")); s.pt(x + 2, y - 11, hexa("#FFFFFF"))               # visière
    s.contour(G_SOMBRE)
    return s


def bouffee(j, cx, cy, r, c=hexa("#FFFFFF")):
    for dx, dy, k in ((0, 0, 1), (-r * .7, r * .3, .7), (r * .7, r * .3, .7), (0, -r * .6, .6)):
        j.ellipse(cx + dx, cy + dy, r * k, r * k, c)


def fantome(j, cx, cy):
    j.ellipse(cx, cy, 3, 3, hexa("#FFFFFF")); j.rect(cx - 3, cy, 7, 3, hexa("#FFFFFF"))
    for k in (-3, -1, 1, 3):
        j.pt(cx + k, cy + 3, hexa("#FFFFFF"))
    j.pt(cx - 1, cy - 1, G_SOMBRE); j.pt(cx + 1, cy - 1, G_SOMBRE)


def bulle_question(j, cx, cy):
    j.rect(cx - 3, cy - 4, 7, 8, hexa("#FFFFFF")); j.pt(cx - 1, cy + 4, hexa("#FFFFFF")); j.pt(cx - 2, cy + 5, hexa("#FFFFFF"))
    texte(j, cx - 1, cy - 2, "?", lambda i: G_SOMBRE, 1)


def etincelle(j, cx, cy, r, c):
    j.trait(cx - r, cy, cx + r, cy, c); j.trait(cx, cy - r, cx, cy + r, c); j.pt(cx, cy, hexa("#FFFFFF"))


def feu(j, cx, cy, a, c):
    """Fusée du feu d'artifice : l'éclatement en étoile, qui s'ouvre et retombe en trois images."""
    if 0 <= a < 3:
        r = 3 + a * 3
        for k in range(10):
            an = k * math.pi / 5
            j.pt(cx + math.cos(an) * r, cy + math.sin(an) * r + a * a * .6, c if a < 2 else melange(c, G_SOMBRE, .4))
            if a < 2:
                j.pt(cx + math.cos(an) * r * .6, cy + math.sin(an) * r * .6, hexa("#FFFFFF"))


def clear(j, y, f):
    s = "CLEAR!"
    t = g.Toile(GW, 16)
    teintes = (OR[3], hexa("#FFFFFF"), CYAN[3], MAGENTA[3])
    texte(t, (GW - largeur(s, 2)) // 2, 2, s, lambda i: teintes[(i + f) % 4] if f >= 0 else OR[3], 2)
    t.contour(G_SOMBRE)
    for yy in range(t.h):
        for xx in range(t.l):
            if t.p[yy][xx][3]:
                j.pt(xx + 1, y + yy + 1, G_SOMBRE)                         # ombre portée
    for yy in range(t.h):
        for xx in range(t.l):
            if t.p[yy][xx][3]:
                j.pt(xx, y + yy, t.p[yy][xx])


def confettis_jeu(j, temps):
    """Pluie de confettis dans le jeu (le client : pas sur le personnage, « à la limite dans le jeu vu sur la télé »)."""
    couleurs = (hexa("#FF2D95"), hexa("#3CE6FF"), hexa("#FFD84A"), hexa("#7DF55A"), hexa("#B783F5"), hexa("#FFFFFF"))
    for k in range(34):
        x = (k * 37 + 11 + math.sin(temps * .9 + k) * 3) % GW
        y = (temps * (3 + k % 3) + k * 7) - 8 - (k % 5) * 6
        if 0 <= y < GH - 4:
            c = couleurs[k % len(couleurs)]
            j.pt(x, y, c)
            if (k + temps) % 2:
                j.pt(x + 1, y, c)


def jeu(e, f):
    """Une image du jeu (145×65 pixels du jeu) pour l'état e."""
    j = g.Toile(GW, GH)
    marches, coffre, cache, tire = 0, 0, True, False                      # escalier (0..1), coffre, levier caché, tiré
    hx, hy, pose, effets = DEPART, SOLG, "repos", []
    if e == 0:                                                            # l'essai : il court, saute, retombe dans le gouffre
        hx, hy, pose = ((DEPART + f * 11, SOLG, "course") if f < 4 else
                        ((63, 39, "saut"), (70, 37, "saut"), (75, 45, "chute"), (78, 55, "chute"))[f - 4])
    elif e == 1:                                                          # la chute : pouf, un fantôme s'envole, il réapparaît
        pose = "repos"
        if f < 3:
            hx = None
            effets.append(lambda j: bouffee(j, 78, 59, (5, 4, 2.5)[f]))
            effets.append(lambda j: fantome(j, 78 + f, 52 - f * 7))
        elif f in (4, 6):
            hx = None                                                     # il clignote en réapparaissant
    elif e == 2:                                                          # bloqué : il trépigne au départ, un « ? » au-dessus de lui
        pose = "tape"
        effets.append(lambda j: bulle_question(j, DEPART + 1, SOLG - 21 - (f // 2) % 2))
    elif e == 3:                                                          # l'astuce : derrière le buisson, le levier
        hx = (DEPART + 6, DEPART + 12, BUISSON - 3, BUISSON - 3, BUISSON - 3, BUISSON - 3, BUISSON - 3, BUISSON - 3)[f]
        pose = ("course", "course", "tire", "tire", "repos", "repos", "joie", "repos")[f]
        cache, tire = f < 2, f >= 3
        marches = max(0, (f - 3) / 4)
        if f == 3:
            effets.append(lambda j: etincelle(j, BUISSON + 9, SOLG - 9, 2, OR[4]))
        if 4 <= f <= 6:
            effets.append(lambda j: [bouffee(j, BORD + 4 + k * 9.5, GH - 3, 2.5, hexa("#C9B8E8")) for k in range(4)])
    elif e == 4:                                                          # la montée : il court et grimpe les marches
        marches, cache, tire = 1, False, True
        hx, hy, pose = ((BUISSON + 2, SOLG, "course"), (45, SOLG, "course"), (53, SOLG, "course"), (BORD + 4, SOLG - 2, "saut"),
                        (BORD + 14, SOLG - 6, "saut"), (BORD + 23, SOLG - 10, "saut"), (FALAISE + 3, CORNICHE, "course"),
                        (FALAISE + 13, CORNICHE, "course"))[f]
    elif e == 5:                                                          # le coffre s'ouvre, CLEAR descend
        marches, cache, tire = 1, False, True
        hx, hy = (COFFRE - 11, COFFRE - 8, COFFRE - 8, COFFRE - 8, COFFRE - 8, COFFRE - 8, COFFRE - 8, COFFRE - 8)[f], CORNICHE
        pose = ("course", "repos", "tire", "joie", "joie", "joie", "joie", "joie")[f]
        coffre = 1 if f >= 2 else 0
        if f >= 2:
            effets.append(lambda j: [etincelle(j, COFFRE + dx, CORNICHE - 12 - (f - 2) * 2 - dy, 1 + (f + dx) % 2, OR[4])
                                     for dx, dy in ((-4, 0), (3, 3), (0, 6))])
        if f >= 4:
            effets.append(lambda j: clear(j, (-14, 14, 8, 10)[f - 4], -1))
    elif e == 6:                                                          # feu d'artifice
        marches, cache, tire, coffre = 1, False, True, 1
        hx, hy, pose = COFFRE - 8, CORNICHE, "joie"
        effets.append(lambda j: clear(j, 10, f))
        for k, (cx, cy, c) in enumerate(((30, 14, MAGENTA[3]), (78, 8, CYAN[3]), (110, 20, OR[3]), (52, 24, VERT[3]))):
            effets.append(lambda j, k=k, cx=cx, cy=cy, c=c: feu(j, cx, cy, (f - k * 2) % 8, c))
    decor(j, e, f, marches, coffre)
    buisson(j)
    if not cache:                                                         # trouvé : le levier sort du buisson
        levier(j, tire)
    for fx in effets:
        fx(j)
    if hx is not None:
        s = heros(pose, f)
        for y in range(s.h):
            for x in range(s.l):
                if s.p[y][x][3]:
                    j.pt(hx - 7 + x, hy - 15 + y, s.p[y][x])
    if e == 5 and f >= 4 or e == 6:                                       # les confettis de la victoire : dans le jeu
        confettis_jeu(j, f - 4 if e == 5 else 4 + f)
    if e == 3 and 4 <= f <= 6:                                            # le sol tremble pendant que l'escalier monte
        j.p = [ligne[1:] + ligne[:1] for ligne in j.p] if f % 2 == 0 else j.p
    return j


# ================================================================ l'écran
def ecran(e, f):
    """L'image f de l'état e de la télé. 7 : le logo apparaît sur la dernière image du feu d'artifice ; 8 : il reste ;
    9 : il s'efface sur la première image de la partie."""
    k = (.5 if f == 0 else 1) if e == 7 else 1 if e == 8 else 1 - (f // 2) / 3 if e == 9 else 0   # fondus en paliers
    e, f = (6, N - 1) if e in (7, 8) else (0, 0) if e == 9 else (e, f)
    t, jx, jy = Fine(LE, H), 20, 11
    t.halo(165, 76, 150, hexa("#4C7BFF"), 70); t.halo(110, 70, 90, VIOLET[3], 50); t.halo(225, 80, 90, CYAN[3], 50)   # rétroéclairage
    # le meuble : plateau, deux tiroirs, la console dans sa niche, un ruban de diodes dessous
    t.zone(28, 148, 302, SOL - 1, lambda x, y: ton(BOIS, .7 - .5 * (y - 148) / 30 + (grain(x // 6, y, 2) - .5) * .08, x, y))
    t.rect(28, 148, 275, 2, BOIS[4]); t.rect(28, SOL - 3, 275, 2, CYAN[3]); t.halo(165, SOL, 130, CYAN[2], 40)
    for x0 in (40, 196):
        t.rect(x0, 156, 94, 16, BOIS[1]); t.rect(x0, 156, 94, 1, BOIS[0]); t.rect(x0 + 40, 163, 14, 2, BOIS[4])
    t.rect(146, 154, 40, 18, BOIS[0]); t.rect(150, 160, 32, 9, FAUTEUIL[3]); t.rect(150, 160, 32, 1, FAUTEUIL[4])
    t.rect(176, 163, 3, 2, CYAN[3] if f % 4 < 3 else CYAN[1])
    # le téléviseur : pieds, cadre, écran
    for x in (78, 252):
        t.rect(x - 9, 146, 18, 3, BLANC[1]); t.rect(x - 2, 140, 4, 7, BLANC[0])
    pave(t, 12, 4, 318, 146, 6, lambda x, y: ton(FAUTEUIL, .55 - .4 * (y - 4) / 142, x, y))
    t.rect(17, 5, 296, 1, FAUTEUIL[4]); t.rect(163, 143, 4, 1, CYAN[3])
    P.etape("meuble et télé", t)
    j = jeu(e, f)
    for y in range(GH):
        for x in range(GW):
            c = j.p[y][x]
            t.rect(jx + x * 2, jy + y * 2, 2, 2, c)
    t.zone(jx, jy, jx + 289, jy + 129, lambda x, y: alpha(LUMIERE, 26) if 0 < (x - jx) - (y - jy) * .9 < 40 or 70 < (x - jx) - (y - jy) * .9 < 78 else None)   # reflet de la dalle
    P.etape("le jeu", t)
    t.contour()
    t.reflet(SOL, H - SOL, f)
    P.etape("reflet au sol", t)
    voile_logo(t, LJ, k)
    return t


VOILE = hexa("#0B0718")


def voile_logo(t, gauche, k):
    """La fin : un voile de nuit sur toute la scène (630 pixels : le joueur à gauche, la télé à droite ; cette planche
    commence à `gauche`), bords fondus, et le logo textuel de MyGamingTips au centre avec son halo. k : 0 (rien) à 1."""
    if k <= 0:
        return
    L, lw = LJ + LE, 440
    lh, px = logo_textuel(lw)
    lx, ly = (L - lw) // 2 - gauche, (H - lh) // 2 - 10
    pose = t.pt                                                           # transparence tramée : la palette reste celle de la scène
    for y in range(t.h):
        for x in range(t.l):
            X = x + gauche
            bord = 1 if t.p[y][x][3] else max(0, min(1, X / 40, (L - 1 - X) / 40, y / 30, (H - 1 - y) / 18))
            a = round(255 * k * bord)                                     # plein sur la scène, fondu seulement sur le fond de page
            if a:
                pose(x, y, alpha(VOILE, a))
    for cx, r, c, force in ((L / 2 - gauche, 170, VIOLET[2], 80), (L / 2 - gauche + 90, 110, CYAN[2], 50)):   # le halo du logo
        for y in range(max(0, int(ly + lh / 2 - r)), min(t.h, int(ly + lh / 2 + r))):
            for x in range(max(0, int(cx - r)), min(t.l, int(cx + r))):
                d = math.hypot(x - cx, y - ly - lh / 2) / r
                if d < 1:
                    pose(x, y, alpha(c, round(force * k * (1 - d) ** 2)))
    for j in range(lh):
        for i in range(lw):
            c = px[j * lw + i]
            if c[3] and 0 <= lx + i < t.l:
                pose(lx + i, ly + j, alpha(c, round(c[3] * k)))


# ================================================================ la main et la manette du joueur
# Le joueur lui-même (style manga, demande du client du 2026-12-20) est peint dans generer_manga.py ; restent ici les
# pièces qu'il emprunte : le poing qui tient la manette, la manette de profil, le téléphone, le logo.
NJ = 12                                     # images par état du joueur
TRAIT = hexa("#140A1E")                     # le liseré des pièces


def unite(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1
    return dx / n, dy / n, n


def main_tient(k, ma, co, geste, f, PEAU=PEAU):
    """La main : le poing qui serre la manette, pouce sur le stick (il tape) ; ouverte quand elle ne tient rien ; ou
    index levé, ou doigts sur la tête."""
    ux, uy, _ = unite(co, ma)
    vers, loc = repere(ma, (ux, uy))
    if geste in ("index", "tete"):
        k.disque(ma[0], ma[1], 4.4, 3.9, lambda x, y: ton(PEAU, .72 - .45 * (y - ma[1] + 4) / 8, x, y))
    if geste == "index":
        membre(k, (ma[0] + 1, ma[1] - 2), (ma[0] + 1.6, ma[1] - 11), 1.6, 1.4, PEAU, .8)
        for j in range(3):
            k.disque(ma[0] + 3.4, ma[1] - 1 + j * 2.2, 1.6, 1.2, lambda x, y: PEAU[3])
    elif geste == "tete":
        for j in range(4):
            membre(k, ma, (ma[0] + ux * 6 + (j - 1.5) * 2.4, ma[1] + uy * 6 - 2), 1.4, 1.2, PEAU, .75)
    elif geste == "pose":   # ouverte : dos de la main, quatre doigts un peu fléchis, le pouce le long
        k.disque(ma[0], ma[1], 3.6, 3.2, lambda x, y: ton(PEAU, .7 - .4 * (y - ma[1] + 3) / 7, x, y))
        doigts = [((1.6, 1.8 - j * 1.6), (5.6 - abs(j - 1.2) * .7, 1.2 - j * 1.8), (7 - abs(j - 1.2) * .8, -.4 - j * 1.8)) for j in range(4)]
        for j, (a0, a1, a2) in enumerate(doigts):
            membre(k, vers(*a0), vers(*a1), 1.15 - j * .05, 1.05 - j * .05, PEAU, .72 - j * .04)
            membre(k, vers(*a1), vers(*a2), 1.05 - j * .05, .9 - j * .05, PEAU, .6 - j * .04)
        for (a0, a1, _), (b0, b1, _) in zip(doigts, doigts[1:]):
            k.trait(*vers(a1[0] - .6, (a1[1] + b1[1]) / 2), *vers((a0[0] + b0[0]) / 2 + 1.2, (a0[1] + b0[1]) / 2), PEAU[1])
        membre(k, vers(-.6, 2.4), vers(3.4, 3.4), 1.35, 1.1, PEAU, .84)   # le pouce
    else:   # le poing, compact, serre l'arrière de la manette : dos de la main en volume, quatre doigts enroulés autour de
            # la poignée (l'index un peu tendu sous le corps), le pouce posé sur le stick
        leve, incl, presse = doigte(f) if geste == "tape" else (0, 0, 0)
        # chaque doigt sur son calque, cerné : de l'auriculaire à l'index, puis le dos de la main, puis le pouce
        doigts = (((2.6, 3.8), (9, 3), (12 - presse, 1.2)),            # l'index, recourbé sur la gâchette
                  ((2.8, 1.8), (6.2, .4), (6.3, -.9)),                    # majeur, annulaire, auriculaire : serrés autour de la poignée
                  ((2.6, -.1), (4.9, -1.7), (4.7, -2.9)),
                  ((2.2, -1.9), (3.4, -3.6), (3, -4.7)))
        for j, (p0, p1, p2) in reversed(list(enumerate(doigts if geste != "serre" else ()))):   # la main du fond : ses doigts sont derrière la manette
            def doigt(c, p0=p0, p1=p1, p2=p2, j=j):
                membre(c, vers(*p0), vers(*p1), 1.3 - j * .06, 1.15 - j * .06, PEAU, .74 - j * .06)
                membre(c, vers(*p1), vers(*p2), 1.15 - j * .06, .95 - j * .05, PEAU, .58 - j * .06)
            calque(k, doigt, (vers(*p0), vers(*p1), vers(*p2)))
        dos = [vers(-.6 + 4 * math.cos(i * math.pi / 8), 2.4 + 4.1 * math.sin(i * math.pi / 8)) for i in range(16)]
        calque(k, lambda c: relief(c, dos, PEAU, 2.6, 0), dos)
        for j in range(3):                                                # les jointures, sur l'arête du poing
            k.pt(*vers(3, 3.4 - j * 1.8), PEAU[4])
        if geste != "serre":                                              # le pouce, couché sur le dessus, posé sur le stick
            def pouce(c):
                membre(c, vers(-2, 5.8), vers(.4, 8.4), 1.7, 1.55, PEAU, .84)
                membre(c, vers(.4, 8.4), vers(3.4 + incl, 10.6 + leve), 1.55, 1.3, PEAU, .92)
                c.pt(*vers(3.9 + incl, 10.7 + leve), PEAU[5])             # l'ongle
            calque(k, pouce, (vers(-2, 5.8), vers(3.4 + incl, 10.6 + leve)))


def doigte(f):
    """Le jeu des doigts à l'image f : le pouce pousse le stick d'un côté, de l'autre, se lève et retombe ; l'index presse
    la gâchette."""
    return (.9 if f % 6 == 5 else 0), (0, .7, 1, .6, -.6, 0)[f % 6], (.8 if f % 4 in (2, 3) else 0)


# La manette, de PROFIL comme toute la scène. Le client : « la manette doit être comme vue de profil, la scène est vue
# de côté » et « des shaders de pixel animés en HD, pas un svg qui bouge ». Chaque pièce est un profil en coordonnées
# locales (a vers l'avant, b vers le haut ; l'origine au creux de la poignée, là où le poing la serre), peint en volume
# par relief() : coque laquée, bumper et gâchette mats, sticks en caoutchouc, voyant ; sticks et gâchette bougent.
COQUE = gamme("#1A1030", "#2E2350", "#4A3F72", "#6E6596", "#958EBA", "#BDB8DA", "#E0DDF2", "#FFFFFF")   # blanc nacré, ombres violettes
GOMME = gamme("#0C0816", "#1A1428", "#2C2340", "#43385E", "#62567F", "#8A7EA8")                          # caoutchouc, plastique mat
# Proportions de dessin animé : la manette est plus grande que nature, le poing la tient par l'arrière et son corps
# (coque, diode, boutons, second stick, bumper, gâchette) dépasse devant ; à taille réelle, de profil, la main la cachait.
# La silhouette d'une manette de profil : un coin arrondi. Dessus (les sticks), avant épais (bumper et gâchette
# empilés), dessous creusé en diagonale où les doigts s'enroulent, poignée qui file vers l'arrière et finit en pointe
# arrondie. Elle est un peu plus grande que nature : de profil, à taille réelle, la main la cachait.
COQUE_PROFIL = [(-5.4, 5), (-3, 7.7), (2.5, 8.6), (9.7, 8.6), (15, 7.9), (17.6, 6), (18.1, 3.1), (16.9, 1), (14, .2), (8.5, .2),
                (5.6, -1.2), (3, -3.8), (1.3, -6.7), (-.6, -8.4), (-3.2, -8.4), (-5.2, -6.5), (-6.4, -2.4), (-6.4, 1.9)]
BUMPER = [(14, 9.2), (16.9, 8.4), (18.8, 6), (19.1, 4.6), (18.1, 4.3), (17.6, 6), (16, 7.7), (14, 8.3)]   # coiffe l'arête avant
GACHETTE = [(12.1, .7), (15.2, .5), (16, -1.4), (15.2, -3.8), (13.6, -5.3), (12.4, -4.8), (13.1, -2.9), (12.6, -1)]   # sous l'avant
JOINTURE = [(-6.4, 2.6), (2.5, 3.8), (10.9, 4.3), (17.9, 4.1)]
VOYANT = ((17.5, 4.6), (17.9, 2.2))        # la barre lumineuse, sur la face avant : elle regarde la télé


def dedans(pts, a, b):
    """Le point (a, b) est-il dans le polygone ? (lancer de rayon)"""
    r = False
    for (a0, b0), (a1, b1) in zip(pts, pts[1:] + pts[:1]):
        if (b0 > b) != (b1 > b) and a < a0 + (b - b0) * (a1 - a0) / (b1 - b0):
            r = not r
    return r


def repere(o, u):
    """Repère d'un objet tenu : a le long de u (vers l'avant), b à angle droit (vers le haut). (vers l'écran, vers le repère)"""
    (ox, oy), (ux, uy) = o, u
    return (lambda a, b: (ox + a * ux + b * uy, oy + a * uy - b * ux),
            lambda x, y: ((x - ox) * ux + (y - oy) * uy, (x - ox) * uy - (y - oy) * ux))


def norme(x, y, z):
    n = math.sqrt(x * x + y * y + z * z) or 1
    return x / n, y / n, z / n


# ================================================================ le volume au pixel (partagé avec generer_sprites_hd.py
# et generer_pixelart_hd.py) : les techniques du pixel art professionnel lues dans les skills de pixel-plugin.
SOLEIL = norme(-.5, -.72, .55)             # la lumière : en haut, à gauche, devant
MIROIR = norme(SOLEIL[0], SOLEIL[1], SOLEIL[2] + 1)
NUIT_VIOLETTE = hexa("#140A1E")


def rampe_hs(base, n=8, decalage=.07, ombre=.74, lumiere=.13):
    """n teintes de la plus sombre à la plus claire, autour de `base` : la teinte glisse vers le violet (ombre) dans
    les sombres et vers le jaune (lumière) dans les clairs ; les clairs se désaturent, rien n'atteint le noir ni le blanc."""
    r, g_, b, _ = hexa(base)
    h, s, v = colorsys.rgb_to_hsv(r / 255, g_ / 255, b / 255)

    def glisse(cible, k):
        d = ((cible - h + .5) % 1) - .5
        return (h + max(-abs(d), min(abs(d), decalage * k)) * (1 if d >= 0 else -1)) % 1
    teintes = []
    for i in range(n):
        t = i / (n - 1)
        hh = glisse(ombre, 1 - 2 * t) if t < .5 else glisse(lumiere, 2 * t - 1)
        ss = min(1, s * (1.08 - .1 * t) * (1 - .55 * max(0, t - .62) / .38))
        vv = min(.97, max(.12, v * (.2 + 1.02 * t) + .06 * max(0, t - .7) / .3))
        rr, gg, bb = colorsys.hsv_to_rgb(hh, ss, vv)
        teintes.append((round(rr * 255), round(gg * 255), round(bb * 255), 255))
    return teintes


def poly(pts):
    return lambda x, y: dedans(pts, x, y)


def ovale(cx, cy, rx, ry):
    return lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1


def boite_de(pts, m=2):
    return (int(min(x for x, y in pts)) - m, int(min(y for x, y in pts)) - m, int(max(x for x, y in pts)) + m, int(max(y for x, y in pts)) + m)


def chanfrein(masque):
    """La distance de chaque pixel du masque à son bord (chanfrein 1 / 1,414, deux passes ; 0 hors du masque)."""
    m = [[1e9 if v else 0. for v in ligne] for ligne in masque]
    Hh, L = len(m), len(m[0])
    for j in range(1, Hh - 1):
        for i in range(1, L - 1):
            if m[j][i]:
                m[j][i] = min(m[j][i], m[j][i - 1] + 1, m[j - 1][i] + 1, m[j - 1][i - 1] + 1.414, m[j - 1][i + 1] + 1.414)
    for j in range(Hh - 2, 0, -1):
        for i in range(L - 2, 0, -1):
            if m[j][i]:
                m[j][i] = min(m[j][i], m[j][i + 1] + 1, m[j + 1][i] + 1, m[j + 1][i + 1] + 1.414, m[j + 1][i - 1] + 1.414)
    return m


def reliefs(m, r, haut=1.0):
    """Le relief arrondi qu'on tire des distances au bord : un biseau en quart de cercle de rayon r."""
    return [[haut * r * math.sqrt(max(0, 1 - (1 - min(1, (d - .5) / r)) ** 2)) if d else 0 for d in ligne] for ligne in m]


def volume(k, forme, boite, gm, r=3.0, brille=14, lisere=None, force=.75, amb=.14, haut=1.0, pt=None):
    """Le « shader » au pixel. La distance au bord de `forme` (prédicat (x, y), dans `boite`, au chanfrein) donne un
    relief arrondi, donc une normale à chaque pixel : lumière diffuse d'en haut à gauche, reflet sur l'arête tournée
    vers la lumière (brille : 0 = mat), liseré de néon `lisere` sur le côté droit, passages entre teintes tramés
    (Bayer). Pas d'ombrage « en coussin » : la lumière vient d'un côté. `haut` : la hauteur du relief ; `pt` : le
    pinceau au pixel réel (par défaut k.pt)."""
    pt = pt or k.pt
    x0, y0, x1, y1 = boite
    x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(k.l - 1, int(x1)), min(k.h - 1, int(y1))
    L, Hh = x1 - x0 + 3, y1 - y0 + 3                                      # une marge d'un pixel, hors de la forme
    m = chanfrein([[0 < i < L - 1 and 0 < j < Hh - 1 and forme(x0 + i - 1, y0 + j - 1) for i in range(L)] for j in range(Hh)])
    hs = reliefs(m, r, haut)
    n = len(gm) - 1
    plat = (amb + (1 - amb) * SOLEIL[2] ** 1.15) * n                       # la face plate tombe pile sur une teinte :
    cale = round(plat) - plat                                             # pas de damier sur les grandes surfaces
    for j in range(1, Hh - 1):
        for i in range(1, L - 1):
            if not m[j][i]:
                continue
            x, y = x0 + i - 1, y0 + j - 1
            nx, ny, nz = norme(hs[j][i - 1] - hs[j][i + 1], hs[j - 1][i] - hs[j + 1][i], 2)
            seuil = (BAYER[y % 4][x % 4] + .5) / 16
            v = (amb + (1 - amb) * max(0, nx * SOLEIL[0] + ny * SOLEIL[1] + nz * SOLEIL[2]) ** 1.15) * n + cale
            e = max(0, min(n, int(v)))
            c = gm[min(n, e + (min(1, max(0, (v - e - .5) * 2.4 + .5)) > seuil))]   # trame seulement dans les bandes de passage
            if brille and max(0, (nx * MIROIR[0] + ny * MIROIR[1] + nz * MIROIR[2]) - .93) / .07 * brille / 14 > seuil:
                c = gm[-1]                                                # le reflet : seulement sur l'arête tournée vers la lumière
            if lisere and force * max(0, nx * .92 - ny * .12) ** 2.2 > seuil:
                c = melange(c, lisere, .5)
            pt(x, y, c)


def selout(t, sombre=NUIT_VIOLETTE, force=.7, boite=None):
    """Contour sélectif : chaque pixel du liseré prend la couleur de ce qu'il borde, assombrie vers un violet nuit, au
    lieu d'un trait noir uniforme ; il ne se pose pas sur un liseré déjà posé."""
    p, l, h = t.p, t.l, t.h
    x0, y0, x1, y1 = boite or (0, 0, l - 1, h - 1)
    bord = []
    for y in range(max(0, y0), min(h, y1 + 1)):
        for x in range(max(0, x0), min(l, x1 + 1)):
            if p[y][x][3] < 40:
                for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                    if 0 <= x + dx < l and 0 <= y + dy < h and p[y + dy][x + dx][3] > 200:
                        bord.append((x, y, p[y + dy][x + dx]))
                        break
    for x, y, c in bord:
        p[y][x] = melange(c, sombre, force)
    return t


@lru_cache(None)
def decale(c, k):
    """La couleur c, k crans plus claire (k > 0 : la teinte glisse vers le jaune) ou plus sombre (k < 0 : vers le
    violet, un peu plus saturée). Les traits presque noirs ne bougent pas."""
    r, g_, b, a = c
    h, s, v = colorsys.rgb_to_hsv(r / 255, g_ / 255, b / 255)
    if v < .16 or not k:
        return c
    d = (((.74 if k < 0 else .13) - h + .5) % 1) - .5
    h = (h + max(-abs(d), min(abs(d), .022 * abs(k))) * (1 if d >= 0 else -1)) % 1
    s = min(1, s * (1 + .07 * -k)) if k < 0 else s * (1 - .06 * k)
    rr, gg, bb = colorsys.hsv_to_rgb(h, s, min(.97, max(.08, v * (1 + .16 * k))))
    return round(rr * 255), round(gg * 255), round(bb * 255), a


def modeler(t, boite=None, r=5.0, gain=1.9, lisere=None, force=.7, cel=False):
    """Le modelé d'un personnage déjà peint, au pixel : sa silhouette donne un relief arrondi (comme volume()), donc
    une normale ; chaque pixel garde son détail (pli, couture, visage) mais s'éclaircit du côté de la lumière et
    s'assombrit de l'autre, par crans de teinte décalée, tramés seulement dans les bandes de passage ; `lisere` borde
    le côté droit d'un néon."""
    p = t.p
    x0, y0, x1, y1 = boite or (0, 0, t.l - 1, t.h - 1)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(t.l - 1, x1), min(t.h - 1, y1)
    ys = [y for y in range(y0, y1 + 1) if any(p[y][x][3] > 200 for x in range(x0, x1 + 1))]
    if not ys:
        return t
    xs = [x for x in range(x0, x1 + 1) if any(p[y][x][3] > 200 for y in ys)]
    X0, Y0, L, Hh = xs[0] - 1, ys[0] - 1, xs[-1] - xs[0] + 3, ys[-1] - ys[0] + 3
    m = chanfrein([[0 < i < L - 1 and 0 < j < Hh - 1 and p[Y0 + j][X0 + i][3] > 200 for i in range(L)] for j in range(Hh)])
    hs, plat = reliefs(m, r), SOLEIL[2]
    for j in range(1, Hh - 1):
        for i in range(1, L - 1):
            if not m[j][i]:
                continue
            x, y = X0 + i, Y0 + j
            nx, ny, nz = norme(hs[j][i - 1] - hs[j][i + 1], hs[j - 1][i] - hs[j + 1][i], 2)
            seuil = (BAYER[y % 4][x % 4] + .5) / 16
            v = (max(0, nx * SOLEIL[0] + ny * SOLEIL[1] + nz * SOLEIL[2]) - plat) * gain * 2
            if cel:                                                       # dessin animé : une ombre franche, un éclat net
                k = -2 if v < -2.4 else -1 if v < -.75 else 1 if v > 1.15 else 0
            else:
                e = math.floor(v)
                k = max(-3, min(2, e + (min(1, max(0, (v - e - .5) * 2.4 + .5)) > seuil)))
            c = decale(p[y][x], k)
            if lisere and force * max(0, nx * .92 - ny * .12) ** 2.2 > seuil and c[3] == 255:
                c = melange(c, lisere, .45)
            p[y][x] = c
    return t


def relief(k, pts, gm, r, brille, tele=.9):
    """Un polygone en volume, bordé de la lumière de la télé (la manette, le poing)."""
    volume(k, poly(pts), boite_de(pts), gm, r, brille, ECRAN_LUMIERE if tele else None, tele * .85)


def calque(k, dessin, pts):
    """Une pièce de la manette sur son propre calque, cernée, posée par-dessus : le trait la détache de ce qu'elle couvre."""
    boite = (max(0, int(min(x for x, y in pts)) - 3), max(0, int(min(y for x, y in pts)) - 3),
             min(LJ - 1, int(max(x for x, y in pts)) + 3), min(H - 1, int(max(y for x, y in pts)) + 3))
    c = Fine(LJ, H)
    dessin(c)
    selout(c, boite=boite)
    k.coller(c, boite=boite)


def manette(k, o, u, f, joue=False):
    """La manette de profil : coque laquée violette (jointure, poignée grainée, diode), bumper et gâchette mats, deux
    sticks en caoutchouc, deux boutons de couleur. En jeu, le stick du pouce s'incline et la gâchette s'enfonce."""
    vers, loc = repere(o, u)
    leve, incl, presse = doigte(f) if joue else (0, 0, 0)
    coque = [vers(a, b) for a, b in COQUE_PROFIL]
    relief(k, coque, COQUE, 3, 12)
    for (a0, b0), (a1, b1) in zip(JOINTURE, JOINTURE[1:]):                # la jointure des demi-coques : un creux, une lèvre
        k.trait(*vers(a0, b0), *vers(a1, b1), COQUE[1])
        k.trait(*vers(a0 + .3, b0 - 1), *vers(a1 - .3, b1 - 1), COQUE[5])
    for y in range(int(min(y for x, y in coque)), int(max(y for x, y in coque)) + 1):   # le grain antidérapant de la poignée
        for x in range(int(min(x for x, y in coque)), int(max(x for x, y in coque)) + 1):
            a, b = loc(x, y)
            if b < -1.6 and (x + 2 * y) % 4 == 0 and dedans(COQUE_PROFIL, a, b) and k.p[y][x][3]:
                k.pt(x, y, melange(k.p[y][x], COQUE[1], .25))
    (a0, b0), (a1, b1) = VOYANT                                           # la barre lumineuse, deux pixels de large
    for i in range(6):
        a, b = entre(a0, a1, i / 5), entre(b0, b1, i / 5)
        k.pt(*vers(a, b), CYAN[4 if 1 < i < 4 else 3]); k.pt(*vers(a - .9, b), CYAN[2])
    for a, c in ((5.4, VERT), (6.8, MAGENTA)):                            # deux boutons, en dôme
        dome = [vers(a + 1.3 * math.cos(i * math.pi / 6), 8.5 + 1.3 * math.sin(i * math.pi / 6)) for i in range(7)]
        relief(k, dome, c, 1, 8, 0)
    bumper = [vers(a, b) for a, b in BUMPER]
    calque(k, lambda c: relief(c, bumper, VIOLET, 1.6, 24), bumper)
    gachette = [vers(a - presse, b) for a, b in GACHETTE]
    calque(k, lambda c: relief(c, gachette, VIOLET, 1.8, 24), gachette)
    for a, b, i in ((9.7, 8.6, 0), (3, 8.5, incl)):                         # les sticks : tige, chapeau ; celui du pouce s'incline
        tige = [vers(*p) for p in ((a - 1, b - .6), (a + 1, b - .6), (a + 1 + i * .5, b + 1.2), (a - 1 + i * .5, b + 1.2))]
        chapeau = [vers(a + i + da, b + db) for da, db in ((-2.4, 1), (2.4, 1), (2.7, 1.9), (1.8, 2.8), (-1.8, 2.8), (-2.7, 1.9))]
        calque(k, lambda c, t=tige, ch=chapeau: (relief(c, t, GOMME, 1, 0), relief(c, ch, GOMME, 1.3, 20)), tige + chapeau)


def rect_v(x0, y0, x1, y1, r=0):
    """Un rectangle aux coins arrondis de rayon r, comme forme pour volume()."""
    def forme(x, y):
        cx, cy = min(max(x, x0 + r), x1 - r), min(max(y, y0 + r), y1 - r)
        return x0 <= x <= x1 and y0 <= y <= y1 and (x - cx) ** 2 + (y - cy) ** 2 <= r * r + .5
    return forme, (x0 - 1, y0 - 1, x1 + 1, y1 + 1)


def telephone(t, x, y):
    """Le téléphone tenu devant lui, l'écran de MyGamingTips allumé (violet, cartes cyan) qui lui éclaire le visage."""
    t.halo(x - 6, y + 4, 26, VIOLET[3], 120)
    pave(t, x - 6, y - 9, x + 5, y + 10, 2, lambda i, j: FAUTEUIL[0])
    t.rect(x - 5, y - 7, 9, 15, VIOLET[1]); t.rect(x - 5, y - 7, 9, 3, VIOLET[2])
    for k in range(3):
        t.rect(x - 4, y - 3 + k * 4, 7, 3, CYAN[1]); t.rect(x - 4, y - 3 + k * 4, 2, 3, MAGENTA[2])


@lru_cache(None)
def logo_textuel(l):
    """Le logo textuel de l'app (assets/logo/logo1.jpg, fourni par le client), réduit à l pixels de large par ffmpeg ;
    son fond sombre devient transparent (opacité tirée de la luminosité), il se pose donc sur la bulle."""
    h = round(65 * l / 349)
    brut = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(Path(__file__).parent / "assets" / "logo" / "logo1.jpg"),
                           "-vf", f"scale={l}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    assert len(brut) == l * h * 3, "logo1.jpg illisible"
    return h, [tuple(brut[i:i + 3]) + (max(0, min(255, (max(brut[i:i + 3]) - 60) * 3)),) for i in range(0, len(brut), 3)]


# ================================================================ planches
def keyframes(nom, rangs, suite):
    """Les @keyframes CSS qui choisissent la rangée de la planche à chaque tour (step-end : chaque valeur tient jusqu'à
    la suivante)."""
    nombre = lambda v: f"{v:.4f}".rstrip("0").rstrip(".")
    parts, avant = [], None
    for i, r in enumerate(suite):
        if r != avant:
            parts.append(f"{nombre(100 * i / len(suite))}% {{ background-position-y: {nombre(100 * r / (rangs - 1)) + '%' if r else 0}; }}")
            avant = r
    parts.append(f"100% {{ background-position-y: {nombre(100 * suite[-1] / (rangs - 1)) + '%' if suite[-1] else 0}; }}")
    lignes = [" ".join(parts[i:i + 4]) for i in range(0, len(parts), 4)]
    return f"@keyframes {nom} {{ " + ("\n" + " " * 28).join(lignes) + " }"


def ecrire_css(joueurs, ecrans):
    css = Path(__file__).parent / "css" / "variante-a.css"
    s = css.read_text(encoding="utf-8")
    bloc = r"(?:[^{}]|\{[^{}]*\})*"
    for nom, rangs, suite in (("va-ecran-etat", ecrans, [b for a, b in SEQUENCE]), ("va-joueur-etat", joueurs, [a for a, b in SEQUENCE])):
        s, n = re.subn(r"@keyframes " + nom + r"\s*\{" + bloc + r"\}", lambda m: keyframes(nom, rangs, suite), s, count=1)
        assert n == 1, nom
    s, n = re.subn(r"(--img: var\(--joueur, none\); --l: 300; --r: )\d+", rf"\g<1>{joueurs}", s)
    assert n == 1
    s, n = re.subn(r"(--img: var\(--ecran, none\);  --l: 330; --r: )\d+", rf"\g<1>{ecrans}", s)
    assert n == 1
    s, n = re.subn(r"calc\(\d+ \* var\(--tour\)\)", f"calc({len(SEQUENCE)} * var(--tour))", s)
    assert n == 2
    css.write_text(s, encoding="utf-8")


def main():
    import generer_manga as M
    # La boucle repart sans saut : chaque état du joueur finit sur la pose par laquelle commence le suivant, et le
    # fondu final s'éteint sur la toute première image.
    suite = [a for a, b in SEQUENCE]
    for a, b in zip(suite, suite[1:]):
        if a < 9 and b < 9:
            assert M.CLES[a][-1] == (NJ, M.CLES[b][0][1]), (a, b, "une pose saute d'un état à l'autre")
    assert all(len(v) == NJ for v in M.VISAGE.values()) and len(M.CLES) == 9
    SORTIE.mkdir(parents=True, exist_ok=True)
    # Chaque planche passe par Pixelorama : un projet .pxo à calques et à tags d'états (sources-pixelorama/), que
    # Pixelorama exporte lui-même ; un tour de la boucle CSS dure 1,1 s, d'où la cadence.
    P.animation("final-joueur", M.joueur, [(nom, NJ) for nom in M.ETATS], NJ / 1.1, SORTIE / "final-joueur.webp", "logo de fin")
    P.animation("final-ecran", ecran, [(nom, N) for nom in ETATS_ECRAN], N / 1.1, SORTIE / "final-ecran.webp", "logo de fin")
    for langue in M.LANGUES:                                              # ce qu'il dit, une planche par langue du site
        P.animation(f"final-bulles-{langue}", lambda e, f, langue=langue: M.bulles(e, f, langue), [(nom, NJ) for nom in M.ETATS],
                    NJ / 1.1, SORTIE / f"final-bulles-{langue}.webp", "bulles")
    ecrire_css(len(M.ETATS), len(ETATS_ECRAN))
    print(f"css/variante-a.css : {len(SEQUENCE)} tours de 1,1 s")


if __name__ == "__main__":
    main()
