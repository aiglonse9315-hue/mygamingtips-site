# -*- coding: utf-8 -*-
"""
Les cinq sprites qui traversent le fond de page de la version A+ (?variante=d), repeints au pixel réel : creatures,
vaisseau, course, helico, escadrille. Ils étaient peints en « gros pixels » de 3×3 (ToileHD), en aplats ; ils sont
maintenant modelés pixel par pixel, avec les techniques du pixel art professionnel (skills de pixel-plugin) :
  - volume() : un « shader » au pixel. La distance au bord de la forme (chanfrein) donne un relief arrondi, donc une
    normale à chaque pixel : lumière diffuse d'en haut à gauche, reflet spéculaire, liseré de néon à droite, passages
    entre teintes tramés (Bayer). Pas d'ombrage « en coussin » : la lumière vient d'un côté.
  - rampe_hs() : des rampes à teinte décalée (les ombres glissent vers le violet, les lumières vers le chaud) ; jamais
    de noir pur ni de blanc pur.
  - selout() : le contour prend une teinte sombre de la couleur qu'il borde, au lieu d'un trait noir uniforme.
  - un calque par élément (P.etape), que Pixelorama garde séparés dans sources-pixelorama/.
Mêmes tailles et mêmes nombres d'images qu'avant : le CSS ne change pas. Appelé par generer_pixelart_hd.py.
Dessins originaux.
"""
import math

import pixelorama as P
from generer_final import (LUMIERE, NUIT_VIOLETTE, Fine, alpha, boite_de, dedans, hexa, melange, ovale, poly, rampe_hs, selout,
                           ton, volume)

def trait(t, a, b, c, ep=1):
    t.trait(a[0], a[1], b[0], b[1], c, ep)


# ================================================================ la course
VERT_AUTO, ROSE_AUTO = rampe_hs("#36D24A"), rampe_hs("#FF2D95")
NEON_CYAN, NEON_VIOLET = hexa("#3CE6FF"), hexa("#B05CFF")
CAOUTCHOUC, JANTE = rampe_hs("#3A3550", 6, .04), rampe_hs("#B8C2DE", 7, .05)
VITRE = rampe_hs("#2C8FB8", 7, .05)
CAISSE = [(2, -12), (0, -22), (3, -31), (28, -36), (56, -50), (74, -56), (100, -56), (126, -40), (152, -34), (167, -30),
          (173, -24), (174, -15), (170, -11), (4, -10)]
VITRES = [(60, -48), (75, -52), (99, -52), (120, -40), (62, -40)]
AILERON = [(-4, -43), (24, -45), (24, -41), (-2, -39)]
ROUES = (40, 136)


def voiture(etapes, x, sol, f, robe, neon):
    """Une voiture de sport de profil, roulant vers la droite. `etapes` : les couches où peindre (fond, caisse, lumières)."""
    fond, caisse, lumieres = etapes
    y = sol - (f % 2)                                                     # la suspension travaille d'un pixel
    a = lambda dx, dy: (x + dx, y + dy)
    # --- fond : néon sous la caisse, fumée, traits de vitesse
    fond.zone(x - 4, sol - 6, x + 180, sol + 6, lambda i, j: alpha(neon, round(150 * (1 - abs(i - x - 88) / 92)))
              if ((i - x - 88) / 90) ** 2 + ((j - sol) / 4.6) ** 2 <= 1 else None)
    for k in range(4):
        cx = x - 8 - k * 13 - (f % 4) * 3
        fond.disque(cx, y - 16 - k * 2, 4 + k * 1.6, 3.4 + k * 1.2, lambda i, j, k=k: alpha(JANTE[4], 120 - k * 26))
    for k in range(3):
        px = x - 36 - (f * 15 + k * 27) % 66
        fond.trait(px, y - 40 + k * 11, px + 22, y - 40 + k * 11, alpha(LUMIERE, 110))
    # --- caisse : carrosserie en volume, passages de roue creusés, aileron, vitres, pilote, roues
    arche = lambda i, j: any(math.hypot(i - x - rx, j - y + 17) < 21 for rx in ROUES)
    corps = [a(*p) for p in CAISSE]
    volume(caisse, lambda i, j: dedans(corps, i, j) and not arche(i, j), boite_de(corps), robe, 4, 16, neon, .7)
    aileron = [a(*p) for p in AILERON]
    volume(caisse, poly(aileron), boite_de(aileron), robe, 1.5, 20, neon)
    caisse.rect(x + 8, y - 40, 4, 5, robe[1])
    vitres = [a(*p) for p in VITRES]
    volume(caisse, poly(vitres), boite_de(vitres), VITRE, 2, 0, None, amb=.3, haut=.6)
    for i in range(x + 60, x + 121):                                      # reflets qui défilent sur la vitre
        for j in range(y - 52, y - 39):
            if dedans(vitres, i, j) and (i - (j - y) * 1.4 + f * 11) % 30 < 4:
                caisse.pt(i, j, VITRE[-1])
    caisse.rect(x + 94, y - 52, 3, 13, robe[2])                           # montant de portière
    caisse.disque(x + 108, y - 45, 5.5, 5.5, lambda i, j: ton(JANTE, .85 - .5 * (j - y + 50) / 11, i, j))   # casque du pilote
    caisse.rect(x + 109, y - 47, 5, 3, VITRE[1])
    for dx in (0, 4, 8):                                                  # ouïes devant la roue arrière
        trait(caisse, a(66 + dx, -30), a(62 + dx, -18), robe[1])
    trait(caisse, a(96, -38), a(99, -12), robe[1]); trait(caisse, a(102, -30), a(110, -30), robe[1])   # portière, poignée
    for i in range(x + 10, x + 168):                                      # le pli d'épaule, clair
        caisse.pt(i, y - 27 + (i - x) * .02, robe[6])
    an = f * math.pi / 4 / 5
    for rx in ROUES:                                                      # pneu, jante bombée à 5 branches qui tourne
        cx, cy = x + rx, y - 17
        volume(caisse, ovale(cx, cy, 17, 17), (cx - 18, cy - 18, cx + 18, cy + 18), CAOUTCHOUC, 4, 0, neon, .5)
        volume(caisse, ovale(cx, cy, 10.5, 10.5), (cx - 11, cy - 11, cx + 11, cy + 11), JANTE, 3, 18, None)
        for b in range(5):
            u = an * 5 + b * 2 * math.pi / 5
            caisse.trait(cx + math.cos(u) * 3, cy + math.sin(u) * 3, cx + math.cos(u) * 9, cy + math.sin(u) * 9, JANTE[1], 2)
        caisse.disque(cx, cy, 2.4, 2.4, lambda i, j: JANTE[6])
    # --- lumières : phare et son pinceau, feu arrière, filet de lumière qui court sur l'épaule
    lumieres.zone(x + 174, y - 40, x + 240, y + 2, lambda i, j: alpha(LUMIERE, round(90 * (1 - (i - x - 174) / 66)))
                  if abs(j - y + 21) < 1.5 + (i - x - 174) * .26 else None)
    lumieres.disque(x + 170, y - 22, 3, 2.4, lambda i, j: LUMIERE)
    lumieres.halo(x + 171, y - 22, 10, LUMIERE, 150)
    lumieres.rect(x, y - 28, 4, 5, hexa("#FF3D7A")); lumieres.halo(x + 1, y - 26, 12, hexa("#FF3D7A"), 160 if f % 8 < 2 else 90)
    for i in range(36):
        px = x + 160 - (f * 21 + i) % 150
        lumieres.pt(px, y - 28 + (px - x) * .02, alpha(LUMIERE, 230 - i * 6))


def course(f):
    t, sol = Fine(534, 138), 99
    fond, caisse, lumieres = Fine(534, 138), Fine(534, 138), Fine(534, 138)
    voiture((fond, caisse, lumieres), 78, sol, f + 1, VERT_AUTO, NEON_CYAN)
    voiture((fond, caisse, lumieres), 294, sol, f, ROSE_AUTO, NEON_VIOLET)
    return empiler(t, (("vitesse et néons", fond), ("voitures", caisse), ("phares et reflets", lumieres)), sol, 32, f)


def empiler(t, couches, sol, rangs, f, cerner=(1,)):
    """Pose les couches l'une sur l'autre en notant chaque étape pour Pixelorama ; les couches `cerner` reçoivent leur
    contour sélectif ; puis le reflet sur le sol brillant."""
    for i, (nom, c) in enumerate(couches):
        if i in cerner:
            selout(c)
        t.coller(c)
        P.etape(nom, t)
    if sol:
        t.reflet(sol, rangs, f)
    return t


# ================================================================ l'hélicoptère
VERT_HELICO, ROSE_HELICO = rampe_hs("#33C978"), rampe_hs("#FF3D9A")
METAL_HD = rampe_hs("#9AA6C8", 7, .05)
CABINE = [(110, 92), (132, 76), (172, 70), (206, 74), (229, 88), (235, 104), (227, 118), (200, 126), (150, 127), (122, 117)]
POUTRE = [(124, 90), (36, 84), (28, 88), (34, 95), (124, 108)]
DERIVE = [(20, 60), (36, 62), (44, 90), (30, 93)]


def helico(f):
    t, dy = Fine(300, 222), (0, 0, 1, 2, 1, 0)[f % 6]
    faisceau, corps, rotor = Fine(300, 222), Fine(300, 222), Fine(300, 222)
    a = lambda pts: [(x, y + dy) for x, y in pts]
    # --- le projecteur sous le nez balaie le sol
    ox, oy, an = 204, 130 + dy, math.radians(98 + 24 * math.sin(f * math.pi / 3))
    ux, uy = math.cos(an), math.sin(an)
    faisceau.zone(110, oy, 300, 222, lambda x, y: alpha(LUMIERE, round(80 * (1 - le / 92)))
                  if 0 < (le := (x - ox) * ux + (y - oy) * uy) < 92 and abs(-(x - ox) * uy + (y - oy) * ux) < 3 + le * .3 else None)
    sx, sy = ox + ux * 86, oy + uy * 86
    faisceau.disque(sx, sy, 34, 6, lambda x, y: alpha(LUMIERE, 70))
    # --- la cabine, la poutre de queue, la dérive, les patins
    for pts, r in ((POUTRE, 4), (DERIVE, 2.5)):
        volume(corps, poly(a(pts)), boite_de(a(pts)), VERT_HELICO, r, 14, NEON_CYAN, .6)
    cabine = a(CABINE)
    bulle = ovale(208, 96 + dy, 25, 21)
    volume(corps, lambda x, y: dedans(cabine, x, y) and not bulle(x, y), boite_de(cabine), VERT_HELICO, 6, 16, NEON_CYAN, .7)
    volume(corps, lambda x, y: dedans(cabine, x, y) and bulle(x, y), (180, 74 + dy, 236, 120 + dy), VITRE, 5, 24, NEON_CYAN, .5, amb=.3)
    corps.disque(206, 104 + dy, 6, 6, lambda x, y: ton(METAL_HD, .7 - .5 * (y - dy - 98) / 12, x, y))        # le pilote, casqué
    corps.rect(208, 101 + dy, 6, 3, VITRE[1])
    for i in range(140, 200):                                             # la bande rose de la cabine
        for j in range(104, 110):
            if dedans(cabine, i, j + dy) and not bulle(i, j + dy):
                corps.pt(i, j + dy, ton(ROSE_HELICO, .62 - (j - 104) * .06, i, j))
    for x0 in (150, 196):                                                 # jambes de force, puis patins
        corps.trait(x0, 124 + dy, x0 - 6, 142 + dy, METAL_HD[2], 2)
    patin = a([(126, 140), (226, 140), (236, 134), (240, 136), (230, 146), (126, 146)])
    volume(corps, poly(patin), boite_de(patin), METAL_HD, 2, 20)
    volume(corps, poly(a([(198, 122), (210, 122), (210, 132), (198, 132)])), (196, 120 + dy, 212, 134 + dy), METAL_HD, 2, 20)   # le projecteur
    # --- les rotors : disque flou, pales qui tournent, mât ; feux qui clignotent
    rotor.zone(40, 52 + dy, 300, 62 + dy, lambda x, y: alpha(METAL_HD[5], 50) if ((x - 170) / 128) ** 2 + ((y - 57 - dy) / 4) ** 2 <= 1 else None)
    for k in (0, 1):
        c = math.cos(f * math.pi / 3 + k * math.pi)
        rotor.trait(170, 56 + dy, 170 + 128 * c, 56 + dy + 2 * c, METAL_HD[1], 3)
    volume(rotor, poly(a([(165, 56), (175, 56), (176, 72), (164, 72)])), (162, 54 + dy, 178, 74 + dy), METAL_HD, 2, 20)
    rotor.disque(28, 76 + dy, 16, 16, lambda x, y: alpha(METAL_HD[5], 60))
    rotor.trait(28 + 15 * math.cos(f * 1.9), 76 + dy + 15 * math.sin(f * 1.9), 28 - 15 * math.cos(f * 1.9), 76 + dy - 15 * math.sin(f * 1.9), METAL_HD[1], 2)
    rotor.halo(172, 66 + dy, 9, hexa("#FF3D3D"), 230 if f % 3 == 0 else 60)
    rotor.disque(172, 67 + dy, 2, 2, lambda x, y: hexa("#FF6A6A"))
    rotor.halo(36, 92 + dy, 7, hexa("#3DFF8A"), 200)
    rotor.halo(206, 133 + dy, 6, LUMIERE, 230)
    return empiler(t, (("faisceau", faisceau), ("hélicoptère", corps), ("rotors et feux", rotor)), 0, 0, f)


# ================================================================ la fusée
COQUE_FUSEE, ROSE_FUSEE = rampe_hs("#DCE3F6", 8, .05), rampe_hs("#FF2D95")
ROCHE, ROCHE2 = rampe_hs("#8A6A58", 6, .06), rampe_hs("#7C86A6", 6, .05)
FUSELAGE = [(70, 60), (92, 52), (170, 50), (214, 56), (246, 69), (214, 82), (170, 88), (92, 86), (70, 78)]
AILERONS = ([(100, 53), (82, 26), (68, 26), (76, 56)], [(100, 85), (82, 112), (68, 112), (76, 82)])


def vaisseau(f):
    t = Fine(300, 138)
    ciel, fusee, flamme = Fine(300, 138), Fine(300, 138), Fine(300, 138)
    for k in range(9):                                                    # étoiles filantes : la vitesse
        x, y = (k * 71 - f * 34) % 320 - 10, 6 + (k * 29) % 126
        ciel.trait(x, y, x + 10 + (k % 3) * 8, y, alpha(LUMIERE, 70 + (k % 3) * 50))
    for cx, cy, r, roche in (((250 - f * 13) % 330 - 15, 114, 13, ROCHE), ((120 - f * 8) % 330 - 15, 16, 9, ROCHE2)):
        boss = lambda x, y, cx=cx, cy=cy, r=r: math.hypot(x - cx, (y - cy) * 1.15) < r + .9 * math.sin(math.atan2(y - cy, x - cx) * 3 + 1) + .5 * math.sin(math.atan2(y - cy, x - cx) * 7)
        volume(ciel, boss, (int(cx - r - 3), int(cy - r - 3), int(cx + r + 3), int(cy + r + 3)), roche, 3, 0, NEON_VIOLET, .5)
        ciel.disque(cx + r * .3, cy + r * .2, r * .28, r * .22, lambda x, y, roche=roche: roche[1])   # cratère
    # --- la fusée : fuselage, ailerons roses, tuyère, hublots, verrière
    for pts in AILERONS:
        volume(fusee, poly(pts), boite_de(pts), ROSE_FUSEE, 2.5, 16, NEON_CYAN)
    volume(fusee, poly(FUSELAGE), boite_de(FUSELAGE), COQUE_FUSEE, 7, 14, NEON_CYAN, .7)
    nez = lambda x, y: dedans(FUSELAGE, x, y) and x > 222
    volume(fusee, nez, (220, 55, 248, 84), ROSE_FUSEE, 6, 16, NEON_CYAN)
    tuyere = [(72, 58), (56, 52), (56, 86), (72, 80)]
    volume(fusee, poly(tuyere), boite_de(tuyere), METAL_HD, 3, 20)
    for cx in (118, 142):
        fusee.disque(cx, 70, 6, 6, lambda x, y: METAL_HD[1])
        volume(fusee, ovale(cx, 70, 4.4, 4.4), (cx - 5, 65, cx + 5, 75), VITRE, 2, 24, NEON_CYAN, amb=.3)
    volume(fusee, ovale(186, 63, 19, 9), (166, 53, 206, 73), VITRE, 4, 28, NEON_CYAN, .6, amb=.3)
    for i in range(96, 220):                                              # bande rose le long du flanc
        fusee.pt(i, 78, ROSE_FUSEE[3]); fusee.pt(i, 79, ROSE_FUSEE[2])
    # --- la flamme : enveloppe violette, cœur cyan, âme blanche ; elle vacille
    long = (52, 60, 49, 64, 55, 58)[f % 6]
    for couleur, ep, L in ((hexa("#B05CFF"), 17, long), (hexa("#3CE6FF"), 11, long * .78), (hexa("#F2FCFF"), 5, long * .5)):
        def langue(x, y, couleur=couleur, ep=ep, L=L):
            d = (56 - x) / L
            if not 0 <= d <= 1:
                return None
            bord = ep * (1 - d ** 1.6) * (1 + .18 * math.sin(x * .55 + f * 2.1))
            return alpha(couleur, round(235 * (1 - d * .55))) if abs(y - 69) < bord else None
        flamme.zone(56 - L, 50, 56, 88, langue)
    flamme.halo(48, 69, 30, hexa("#3CE6FF"), 90)
    return empiler(t, (("étoiles et astéroïdes", ciel), ("fusée", fusee), ("flamme", flamme)), 0, 0, f)


# ================================================================ la soucoupe et les créatures
COQUE_OVNI, DOME = rampe_hs("#AEB8D8", 8, .05), rampe_hs("#47D8F0", 7, .05)
PEAUX = (rampe_hs("#22D6C2"), rampe_hs("#9BE81C"), rampe_hs("#5BEA3C"))
ROSE = hexa("#FF7AB8")


def creature(t, cx, cy, f, peau, cligne=False):
    """Petite créature : corps rond et laqué, antennes à boules roses, grands yeux, sourire, quatre tentacules qui ondulent."""
    for k in range(4):                                                    # tentacules
        x0 = cx - 15 + k * 10
        for s in range(9):
            x = x0 + math.sin(f * 1.05 + k * 1.7 + s * .6) * 2.2 * s / 9
            t.disque(x, cy + 14 + s * 1.4, 3.2 - s * .22, 1.8, lambda i, j: peau[2])
    for sgn in (-1, 1):                                                   # antennes
        t.trait(cx + sgn * 8, cy - 18, cx + sgn * 13, cy - 30 + math.sin(f + sgn) * 1.5, peau[1], 2)
        volume(t, ovale(cx + sgn * 13, cy - 31 + math.sin(f + sgn) * 1.5, 3.6, 3.6), (cx + sgn * 13 - 5, cy - 37, cx + sgn * 13 + 5, cy - 25),
               rampe_hs("#FF7AB8"), 2, 18)
    volume(t, ovale(cx, cy, 26, 21), (cx - 27, cy - 22, cx + 27, cy + 22), peau, 8, 12, NEON_CYAN, .5)
    for sgn in (-1, 1):                                                   # yeux, joues
        if cligne:
            t.trait(cx + sgn * 9 - 5, cy - 4, cx + sgn * 9 + 5, cy - 4, NUIT_VIOLETTE, 2)
        else:
            t.disque(cx + sgn * 9, cy - 4, 6, 7, lambda i, j: hexa("#F4F6FF"))
            t.disque(cx + sgn * 9 + 1.5, cy - 3, 3.4, 4.4, lambda i, j: NUIT_VIOLETTE)
            t.pt(cx + sgn * 9 + .5, cy - 6, LUMIERE); t.pt(cx + sgn * 9 + 1.5, cy - 5, LUMIERE)
        t.disque(cx + sgn * 17, cy + 5, 3.4, 2, lambda i, j: alpha(ROSE, 150))
    t.trait(cx - 5, cy + 7, cx, cy + 10, NUIT_VIOLETTE, 1); t.trait(cx, cy + 10, cx + 5, cy + 7, NUIT_VIOLETTE, 1)


def creatures(f):
    t = Fine(372, 270)
    rayon, ovni, bestioles = Fine(372, 270), Fine(372, 270), Fine(372, 270)
    bat = (0, 2, 4, 6, 4, 2)[f % 6]
    # --- le rayon tracteur : un cône vert, des anneaux qui montent
    rayon.zone(160, 60, 350, 240, lambda x, y: alpha(hexa("#5BEA3C"), round((30 + (56 if (y + f * 14) % 34 < 5 else 0)) * (1 - (y - 62) / 260)))
               if 62 < y < 236 and abs(x - 255) < 16 + (y - 62) * .28 else None)
    for k in range(6):                                                    # poussière d'étoiles dans le rayon
        rayon.pt(240 + (k * 13 + f * 5) % 30, 90 + (k * 27 - f * 12) % 130, LUMIERE)
    # --- la soucoupe : dôme de verre (et son pilote), coque, feux tournants
    volume(ovni, ovale(255, 34, 25, 20), (229, 13, 281, 48), DOME, 6, 26, NEON_CYAN, .6, amb=.3)
    ovni.disque(256, 36, 6, 7, lambda x, y: ton(PEAUX[2], .5, x, y)); ovni.disque(258, 34, 2, 2, lambda x, y: NUIT_VIOLETTE)
    volume(ovni, ovale(255, 50, 72, 15), (182, 34, 328, 66), COQUE_OVNI, 6, 14, NEON_VIOLET, .7)
    ovni.trait(186, 50, 324, 50, COQUE_OVNI[2])
    for k in range(9):
        x, allume = 199 + k * 14, (k + f) % 3 == 0
        if allume:
            ovni.halo(x, 52, 9, ROSE, 170)
        volume(ovni, ovale(x, 52, 3, 2.6), (x - 4, 48, x + 4, 56), rampe_hs("#FF2D95") if allume else rampe_hs("#6A3AB8"), 1.5, 20)
    ovni.disque(255, 64, 16, 3.4, lambda x, y: hexa("#B6FF9A")); ovni.halo(255, 66, 22, hexa("#5BEA3C"), 150)
    # --- les créatures : celle que le rayon emporte, deux qui flottent
    creature(bestioles, 255, 172 - bat * 2, f, PEAUX[2], cligne=f == 4)
    creature(bestioles, 70, 92 + round(math.sin(f * 1.05) * 3), f + 2, PEAUX[0], cligne=f == 1)
    creature(bestioles, 114, 206 + round(math.cos(f * 1.05) * 3), f + 4, PEAUX[1])
    return empiler(t, (("rayon", rayon), ("soucoupe", ovni), ("créatures", bestioles)), 0, 0, f, cerner=(1, 2))


# ================================================================ l'escadrille
NUAGE = rampe_hs("#ECE6FF", 6, .08)
AVIONS = ((78, 36, 1, rampe_hs("#25C8F0"), rampe_hs("#B05CFF")), (84, 180, 2, rampe_hs("#7FE6FF"), rampe_hs("#FF2D95")),
          (288, 108, 0, rampe_hs("#E4E8F8", 8, .05), rampe_hs("#25C8F0")))
FUSELAGE_AVION = [(0, 20), (8, 13), (40, 7), (104, 2), (138, 4), (158, 11), (164, 22), (154, 33), (110, 37), (40, 31), (8, 27)]
DERIVE_AVION = [(2, 13), (-4, -16), (12, -16), (30, 9)]
AILE = [(58, 25), (118, 23), (106, 50), (70, 52)]                         # l'aile proche, vue un peu de dessous


def nuage(t, cx, cy, k, f):
    bulles = [(cx + dx * k, cy + dy * k, (r + .5 * math.sin(f * math.pi / 4 + dx)) * k) for dx, dy, r in ((-27, 3, 15), (-9, -6, 19), (12, -3, 18), (30, 5, 13))]
    forme = lambda x, y: y < cy + 9 * k and any(math.hypot(x - a, y - b) < q for a, b, q in bulles)
    c = Fine(t.l, t.h)
    volume(c, forme, (int(cx - 48 * k), int(cy - 30 * k), int(cx + 48 * k), int(cy + 10 * k)), NUAGE, 9 * k, 0, NEON_VIOLET, .4, amb=.45)
    for y in range(c.h):                                                  # un nuage est un voile : il laisse passer le ciel
        for x in range(c.l):
            if c.p[y][x][3]:
                t.pt(x, y, alpha(c.p[y][x], 190))


def avion(t, helices, x, y, f, robe, aile):
    a = lambda pts: [(x + px, y + py) for px, py in pts]
    for k in range(2):                                                    # traînées derrière l'aile
        t.trait(x - 60 + (f * 9) % 20, y + 30 + k * 5, x + 58, y + 30 + k * 5, alpha(LUMIERE, 70))
    for pts, gm, r in ((DERIVE_AVION, robe, 2.5), (FUSELAGE_AVION, robe, 6), (AILE, aile, 3)):
        volume(t, poly(a(pts)), boite_de(a(pts)), gm, r, 14, NEON_CYAN, .6)
    for k in range(3):                                                    # bandes en biais sur l'aile
        for e in range(4):
            t.trait(x + 76 + k * 13 + e, y + 27, x + 66 + k * 13 + e, y + 49, aile[6] if k % 2 else aile[2])
    volume(t, poly(a([(4, 18), (34, 16), (32, 22), (6, 24)])), (x + 2, y + 14, x + 36, y + 26), aile, 1.5, 14)   # empennage
    volume(t, ovale(x + 112, y + 6, 16, 8), (x + 95, y - 3, x + 129, y + 12), VITRE, 3, 26, NEON_CYAN, .5, amb=.3)
    t.disque(x + 114, y + 6, 4.6, 4.6, lambda i, j: ton(METAL_HD, .75, i, j)); t.rect(x + 116, y + 4, 4, 2, VITRE[1])
    t.trait(x + 20, y + 18, x + 140, y + 18, robe[6])                     # arête de lumière sur le flanc
    volume(t, poly(a([(150, 10), (166, 14), (166, 24), (150, 28)])), (x + 148, y + 8, x + 168, y + 30), METAL_HD, 2, 20)
    volume(helices, ovale(x + 170, y + 19, 6, 5), (x + 163, y + 13, x + 177, y + 25), METAL_HD, 3, 26)
    helices.disque(x + 172, y + 19, 4, 27, lambda i, j: alpha(METAL_HD[5], 55))
    c = math.cos(f * math.pi / 4 * 3)
    helices.trait(x + 172, y + 19 - 26 * c, x + 172, y + 19 + 26 * c, METAL_HD[1], 3)
    if f % 4 < 2:
        helices.halo(x + 104, y + 50, 8, ROSE, 200)


def escadrille(f):
    t = Fine(510, 258)
    ciel, avions, helices = Fine(510, 258), Fine(510, 258), Fine(510, 258)
    for cx, cy, k, df in ((102, 48, 1.1, 0), (372, 132, 1.4, 2), (452, 226, .9, 4)):
        nuage(ciel, cx - (f * 2) % 8, cy, k, f + df)
    for x, y, df, robe, aile in AVIONS:
        avion(avions, helices, x, y + (0, 1, 2, 1)[(f + df) % 4], f + df, robe, aile)
    return empiler(t, (("nuages", ciel), ("avions", avions), ("hélices et feux", helices)), 0, 0, f)
