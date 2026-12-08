"""Zone lavabo : ce qui ne vaut que pour elle.

Appelé par zones.py pour la zone « lavabo » seulement :
  ajuster(Z)       corrige la scène de la zone d'après les constats du propriétaire (cloison au ras du plan,
                   grande étagère à la place des placards hauts, miroir plus bas, applique LED neuve, bonde décalée…),
                   avec les cotes, leur origine et les écarts au relevé ;
  injecter(html)   ajoute à la page le panneau « Lavabo » (options A et B, essais de vasques et de dessous)
                   et les réglages de page qu'il demande.

La maquette complète (generer.py) n'est pas modifiée : ces choix restent dans la zone tant qu'ils ne sont pas validés.
Les fichiers du panneau sont dans modele/zone_lavabo/ (options.js, options.css, panneau.html, meta.html,
chauffage.js et chauffage.html pour le choix sèche-serviettes / radiateur),
ainsi que la fiche du lavabo annotée pour la zone (fiche_lavabo.png), qui remplace celle de sorties/fiches/.
"""
from pathlib import Path

ICI = Path(__file__).resolve().parent / "zone_lavabo"

ETAGERE_BAS = 180.5          # sol → bas de la grande étagère (101 au-dessus du plan de 79,5) : mesure, à confirmer
ETAGERE_PROF = 30            # proxy
BONDE_DECALAGE = 1.1         # vers la douche, déduit des repères 1 et 12

# Cotes ajoutées ou annotées (section salle_de_bain), insérées après la cote nommée
PARAMS_NOUVEAUX = [
    ("meuble_dessus", "plan_longueur", 99, "mesure", "Modélisé à 98, l'espace entre le muret et le mur droit"),
    ("plan_longueur", "plaque_hauteur", 23, "mesure", "Pas de meuble fermé dessous. 56 + 23 = 79 : on garde 56 et 79,5, soit 23,5"),
    ("plaque_hauteur", "etagere_au_dessus_du_plan", 101, "mesure", "Dessus du plan → bas de la grande étagère, soit 180,5 du sol (à confirmer)"),
    ("etagere_au_dessus_du_plan", "etagere_profondeur", ETAGERE_PROF, "proxy", "Grande étagère non mesurée : profondeur et 2e tablette supposées"),
    ("etagere_profondeur", "miroir", 70, "proxy", "Miroir éventuel, non mesuré : 56 × 70, de 98 à 168, sous l'applique"),
    ("miroir", "applique_longueur", 50, "mesure", "Applique LED choisie (Castorama 8435759608559) : fiche « 500 x 112 x 44 mm »"),
    ("applique_longueur", "applique_saillie", 11.2, "deduit", "112 mm de la fiche, lu comme la saillie depuis le mur (axes non nommés)"),
    ("applique_saillie", "applique_hauteur", 4.4, "deduit", "44 mm de la fiche, lu comme la hauteur du profilé ; posée 1,5 au-dessus du miroir (estimé)"),
    ("bonde_diametre", "bonde_decalage", BONDE_DECALAGE, "deduit", "Vers la douche : bord → bonde 26,5 au repère 1 contre 28,7 au repère 12"),
]
NOTES = {
    "muret_cote_longueur": "Modélisée à 55 : la cloison arrive au bord du plan (constat). Les 40 relevés mesurent sans doute autre chose",
    "mur_lavabo": "Du muret jusqu'au mur de droite. Gardé pour la largeur du plan (relevé 99) : le plan va de mur à mur",
    "vasque_marge_muret": "Repère 18 → façade. Gardé côté douche ; les 32 relevés côté mur droit (repère 4) deviennent 29 pour tenir dans 98",
    "evacuation_base": "Sol → base de l'évacuation, donc fond de la cuve. Profondeur de cuve : 79,5 − 64,3 = 15,2",
}


# Applique LED choisie par le propriétaire : Alpinaluz, 12 W, 1260 lm, 4000 K, IP44, aluminium noir mat, diffuseur polycarbonate
# (Castorama, réf. 8435759608559, 26,95 €). Fiche : « 500 x 112 x 44 mm », axes non nommés : lus longueur × saillie × hauteur.
# Section du profilé, socle et bras : estimés (la fiche ne les donne pas).
APPLIQUE = {"longueur": 50, "saillie": 11.2, "hauteur": 4.4, "profil_prof": 2, "socle_larg": 8, "socle_ep": 1.5,
            "bras_larg": 4, "bras_ep": 1.5, "au_dessus_miroir": 1.5}


def applique(cx, y_mur, z0):
    """Applique LED murale : socle contre le mur, bras, profilé horizontal à 11,2 cm du mur, diffuseur dessous."""
    A, N = APPLIQUE, "#1f2022"
    L, h, yf = A["longueur"], A["hauteur"], y_mur - A["saillie"]          # yf : face avant du profilé
    boite = lambda nom, x0, ya, x1, yb, za, zb, c, plus={}: dict(
        {"nom": nom, "poly": [[x0, ya], [x1, ya], [x1, yb], [x0, yb]], "z0": za, "z1": zb, "couleur": c, "cat": "mobilier",
         "tex": None, "trous": [], "cuve": None, "forme": None}, **plus)
    nom = "Applique LED 50 cm noir mat"
    return [
        boite(nom + " (socle mural, estimé)", cx - A["socle_larg"] / 2, y_mur - A["socle_ep"], cx + A["socle_larg"] / 2, y_mur, z0, z0 + h, N),
        boite(nom + " (bras, estimé)", cx - A["bras_larg"] / 2, yf + A["profil_prof"], cx + A["bras_larg"] / 2, y_mur - A["socle_ep"], z0 + h - A["bras_ep"], z0 + h, N),
        boite(nom + " (profilé alu, 50 × 4,4)", cx - L / 2, yf, cx + L / 2, yf + A["profil_prof"], z0 + 0.2, z0 + h, N),
        boite(nom + " (diffuseur LED)", cx - L / 2 + 0.5, yf + 0.2, cx + L / 2 - 0.5, yf + A["profil_prof"] - 0.2, z0, z0 + 0.2, "#fffbef"),
    ]


def _bornes(o):
    xs, ys = [p[0] for p in o["poly"]], [p[1] for p in o["poly"]]
    return min(xs), min(ys), max(xs), max(ys)


def _decaler_x(o, dx):
    o["poly"] = [[p[0] + dx, p[1]] for p in o["poly"]]
    if o.get("forme"):
        o["forme"]["c"][0] += dx


def _decaler_z(o, dz):
    o["z0"] += dz
    o["z1"] += dz
    if o.get("forme"):
        o["forme"]["c"][2] += dz


def ajuster(Z):
    sol = Z["solides"]
    trouve = lambda nom: next(o for o in sol if o["nom"] == nom)
    plan = trouve("Meuble lavabo")
    x0, y0, x1, y1 = _bornes(plan)                  # plan : du muret au mur droit, du bord avant au mur du miroir

    # Cloison de douche côté lavabo : elle arrive au bord avant du plan (constat), au lieu des 40 relevés
    m = trouve("Muret douche (côté)")
    mx0, _, mx1, my1 = _bornes(m)
    m.update(nom="Cloison douche (côté lavabo), au ras du plan", poly=[[mx0, my1], [mx1, my1], [mx1, y0], [mx0, y0]])
    # Ni panneau bois ni placards hauts : une grande étagère, bas à 180,5
    sol[:] = [o for o in sol if o["nom"] not in ("Panneau bois sous le lavabo", "Placards hauts SDB")]
    # Miroir éventuel 56 × 70 et réglette juste au-dessus, tous deux estimés
    mi = trouve("Miroir")
    mi.update(nom="Miroir (56 × 70, estimé)", z1=mi["z0"] + 70)
    for o in sol:
        if o["nom"].startswith("Robinet lavabo ("):
            o["nom"] = o["nom"].replace("Robinet lavabo (", "Robinet lavabo, estimé (")
        elif o["nom"].startswith(("Bonde", "Siphon lavabo")):
            _decaler_x(o, -BONDE_DECALAGE)
    # Vieille réglette à tube remplacée par l'applique LED choisie (voir APPLIQUE), centrée sur le miroir, juste au-dessus
    sol[:] = [o for o in sol if not o["nom"].startswith("Réglette (")]
    mx0, _, mx1, _ = _bornes(mi)
    sol.extend(applique((mx0 + mx1) / 2, y1, mi["z1"] + APPLIQUE["au_dessus_miroir"]))
    plan["nom"] = "Plan du lavabo (98 × 55, plaque de 56 à 79,5)"
    cuve = trouve("Vasque (cuve)")
    cuve.update(nom="Vasque (cuve, profondeur 15,2)", z1=plan["z1"])
    for z0, z1, nom in ((ETAGERE_BAS, ETAGERE_BAS + 2.5, "Grande étagère, bas à 180,5 (101 au-dessus du plan)"),
                        (220, 222.5, "Grande étagère, 2e tablette (estimée)"),
                        (Z["H"] - 2.5, Z["H"], "Grande étagère, dessus (estimé)")):
        sol.append({"nom": nom, "poly": [[x0, y1 - ETAGERE_PROF], [x1, y1 - ETAGERE_PROF], [x1, y1], [x0, y1]],
                    "z0": z0, "z1": z1, "couleur": "#efe6d2", "cat": "mobilier", "tex": None, "trous": [], "cuve": None, "forme": None})

    # Cotes du modèle
    P = Z["parametres"]
    for p in P:
        if p["section"] == "salle_de_bain" and p["nom"] in NOTES:
            p["note"] = NOTES[p["nom"]]
    for apres, nom, val, origine, note in PARAMS_NOUVEAUX:
        i = next(k for k, p in enumerate(P) if p["nom"] == apres)
        P.insert(i + 1, {"section": "salle_de_bain", "nom": nom, "valeur": val, "origine": origine, "note": note})

    # Écarts au relevé
    Z["controles"] += [
        {"quoi": "Longueur du plan du lavabo", "modele": round(x1 - x0, 1), "mesure": 99},
        {"quoi": "Vasque → mur droit (repère 4 → façade)", "modele": 29, "mesure": 32},
        {"quoi": "Épaisseur de la plaque du plan", "modele": round(plan["z1"] - plan["z0"], 1), "mesure": 23},
        {"quoi": "Cloison douche, côté lavabo (profondeur)", "modele": round(y1 - y0, 1), "mesure": 40},
    ]

    # Cotes dans la 3D
    nouv = []
    for c in Z["cotes3d"]:
        t = c["t"]
        if t == "40" and c["b"][1] < c["a"][1]:
            c.update(b=[c["b"][0], y0, c["b"][2]], t=f"{y1 - y0:g} (relevé 40)")
        elif t == "101":
            continue
        elif t == "99":
            c["t"] = "99 relevé · 98 entre murs"
        elif t == "23":
            c["t"] = "23,5 (relevé 23)"
        elif t == "32":
            c["t"] = "29 (relevé 32)"
        elif t in ("64,3", "20", "Ø 6,3", "trou 3,8"):
            c["a"][0] -= BONDE_DECALAGE
            c["b"][0] -= BONDE_DECALAGE
        elif t[:1].isdigit() and ": " in t:      # repères du profil de la cuve : l'extrémité côté bonde suit la bonde
            c["b"][0] -= BONDE_DECALAGE
        nouv.append(c)
    i = next(k for k, c in enumerate(nouv) if c["t"] == "50")
    nouv.insert(i + 1, {"a": [x1 - 2, y1 - 1, plan["z1"]], "b": [x1 - 2, y1 - 1, ETAGERE_BAS], "t": "101 (plan → étagère)", "o": "mesure"})
    Z["cotes3d"] = nouv
    Z["zone"]["resume"] = Z["zone"]["resume"].replace("placards hauts", "grande étagère")
    chauffage(Z)
    # « Retour palier » (x 638 → 677, y 120 → 127) double ici la cloison de l'entrée et le mur droit : faces confondues,
    # qui font une bande noire dans les rendus Blender. Dans la zone, il ne montre rien de plus : on le retire.
    Z["solides"] = [o for o in Z["solides"] if o["nom"] != "Retour palier"]
    return Z


def _remplacer(html, ancien, nouveau):
    assert html.count(ancien) == 1, f"zone_lavabo : repère introuvable ou ambigu dans la page : {ancien[:60]!r}"
    return html.replace(ancien, nouveau)


def injecter(html):
    lire = lambda f: (ICI / f).read_text()
    r = lambda a, n: _remplacer(html, a, n)
    html = r('<meta name="claude:viewport-fit-sides" content="cover">', lire("meta.html").rstrip("\n") + '\n<meta name="claude:viewport-fit-sides" content="cover">')
    html = r("  .bloc:last-child { border-bottom: 0; }\n", "  .bloc:last-child { border-bottom: 0; }\n" + lire("options.css"))
    html = r('<input type="checkbox" id="equipements" checked> Équipements</label>\n',
             '<input type="checkbox" id="equipements" checked> Équipements</label>\n'
             '        <label class="ligne" for="hauts"><input type="checkbox" id="hauts" checked> Miroir et étagère</label>\n')
    html = r('<span class="sous" id="lp-resultat"></span>\n      </div>\n',
             '<span class="sous" id="lp-resultat"></span>\n      </div>\n' + lire("panneau.html") + lire("chauffage.html"))
    # Réglages de page : la coupe ne touche que les murs (le plan, l'étagère et le mobilier restent entiers),
    # case « Miroir et étagère », matériau transparent
    html = r('    o.cat === "vitre"', '    o.cat === "transparent" ? new THREE.MeshLambertMaterial({ color: o.couleur, transparent: true, opacity: 0.25, depthWrite: false }) :\n    o.cat === "vitre"')
    html = r('      if (!PRO && o.z0 >= coupe) continue;\n      const m = new THREE.Mesh(prisme(etirer(u, o.poly), o.z0, PRO ? o.z1 : Math.min(o.z1, coupe)), materiau(o));',
             '      const m = new THREE.Mesh(prisme(etirer(u, o.poly), o.z0, o.z1), materiau(o));')
    html = r('const coupe = +$("coupe").value, avecEquip = $("equipements").checked;',
             'const coupe = +$("coupe").value, avecEquip = $("equipements").checked, avecHauts = !$("hauts") || $("hauts").checked;')
    html = r('    const coupeO = !PRO || ["mur", "porte", "vitre", "menuiserie"].includes(o.cat) ? coupe : Infinity;',
             '    const coupeO = ["mur", "porte", "vitre"].includes(o.cat) ? coupe : Infinity;')   # ici, la coupe ne touche jamais que les murs
    html = r('    if (!sol && o.z0 >= coupeO) continue;\n',
             '    if (!sol && o.z0 >= coupeO) continue;\n'
             '    if (o.cat === "mobilier" && o.z0 >= 95 && !avecHauts) continue;   // miroir, réglette, étagère\n')
    html = r('$("equipements").onchange = construireFixe;\n', '$("equipements").onchange = construireFixe;\n$("hauts").onchange = construireFixe;\n')
    html = r('function majCoupeMob() { coupeMob.constant = (interieur || PRO ? D.H + 50 : +$("coupe").value) / 100; }',
             'function majCoupeMob() { coupeMob.constant = (D.H + 50) / 100; }   // le mobilier n\'est plus coupé avec les murs')
    html = r("\n// =================================================================== démarrage\n",
             "\n" + (lire("options.js") + "\n" + lire("chauffage.js")).replace("</script", "<\\/script") + "\n// =================================================================== démarrage\n")
    return html


# ---------------------------------------------------------------- chauffage : deux options à comparer
# Option A : sèche-serviettes Noirot Flobain II 750 W blanc (réf. N182312, EAN 3465700055946).
#   Catalogue Noirot 2026 : 500 × 1400 mm, épaisseur 86 mm « installé au mur avec ses pattes », 15,1 kg, IP24, classe II.
#   Tubes ronds horizontaux, boîtier de commande en façade, en bas à droite ; 2 patères clipsables.
#   Répartition des 18 tubes (4 + 6 + 8), diamètres, montants et boîtier : relevés sur la photo du catalogue (estimés).
# Option B : radiateur Bestherm Lara 1000 W blanc, connecté, inertie sèche, façade acier (Leroy Merlin réf. 95511353).
#   Fiche Leroy Merlin : « Dimension (LxHxP): 50 x60 x12 cm », 7,3 kg. Absent du site Bestherm : pas de notice trouvée.
#   Dégagements repris de la notice Thomson/Bestherm Milla (même fabricant) : 250 mm du sol, 250 mm de chaque côté.
#   Arêtes arrondies, caisson, grilles, commande sur le dessus et support : estimés (pas de photo lisible).
FLOBAIN = {"L": 50, "H": 140, "P": 8.6, "bas": 20, "collecteur": 4, "tube": 2.5, "boitier": (13, 8, 5.6)}
FLOBAIN_TUBES = [127, 173, 218, 263, 395, 440, 485, 528, 572, 615, 745, 790, 832, 875, 918, 960, 1003, 1045]   # px, photo
FLOBAIN_PX = (95, 1160)        # haut et bas du montant droit sur la photo
LARA = {"L": 50, "H": 60, "P": 12, "bas": 25, "corps": 8.5, "lateral": 25}


def _boite(nom, x0, y0, x1, y1, z0, z1, couleur, **plus):
    return dict({"nom": nom, "poly": [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], "z0": z0, "z1": z1, "couleur": couleur,
                 "cat": "mobilier", "tex": None, "trous": [], "cuve": None, "forme": None}, **plus)


def _cyl(nom, c, axe, r, l, couleur):
    e = [abs(a) * l / 2 + r for a in axe]
    return _boite(nom, c[0] - e[0], c[1] - e[1], c[0] + e[0], c[1] + e[1], c[2] - e[2], c[2] + e[2], couleur,
                  forme={"type": "cylindre", "c": list(c), "axe": list(axe), "r": r, "r2": r, "l": l})


def flobain(x0, y_mur):
    """Sèche-serviettes contre le mur y = y_mur, de x0 à x0 + 50 ; profondeur vers +y."""
    F, B, nom = FLOBAIN, "#f7f7f5", "Sèche-serviettes Flobain II 750 W"
    x1, z0, z1, c = x0 + F["L"], F["bas"], F["bas"] + F["H"], F["collecteur"]
    yf = y_mur + F["P"]                        # face avant hors-tout
    yc0, ym = yf - c, yf - c / 2               # montants : 4 × 4, axe des tubes au milieu
    pz = lambda px: z1 - (px - FLOBAIN_PX[0]) / (FLOBAIN_PX[1] - FLOBAIN_PX[0]) * F["H"]
    bw, bh, bp = F["boitier"]
    # Face au sèche-serviettes (on regarde vers −y), la droite est du côté des x décroissants : boîtier côté x0 (porte)
    s = [_boite(nom + " (montant gauche)", x1 - c, yc0, x1, yf, pz(1080), z1, B),
         _boite(nom + " (montant droit)", x0, yc0, x0 + c, yf, z0 + bh, z1, B),
         _boite(nom + " (boîtier de commande, estimé)", x0, yf - bp, x0 + bw, yf + 0.4, z0, z0 + bh, "#eceeee"),
         _boite(nom + " (écran)", x0 + bw - 6.5, yf + 0.4, x0 + bw - 1.5, yf + 0.5, z0 + 2.5, z0 + 6, "#5d8fa8")]
    for i, px in enumerate(FLOBAIN_TUBES):
        s.append(_cyl(f"{nom} (tube {i + 1})", (x0 + F["L"] / 2, ym, pz(px)), (1, 0, 0), F["tube"] / 2, F["L"] - 2 * c, B))
    for px in (173, 1003):                     # pattes de fixation au mur, derrière les tubes 2 et 17
        for xp in (x0 + 8, x1 - 8):
            s.append(_cyl(nom + " (patte de fixation)", (xp, (y_mur + yc0) / 2, pz(px)), (0, 1, 0), 1, yc0 - y_mur, "#d9dbdb"))
    for xp, px in ((x1 - 0.3 * F["L"], 150), (x1 - 0.7 * F["L"], 240)):   # 2 patères clipsées (photo : gauche en haut)
        s.append(_cyl(nom + " (patère)", (xp, yf + 1, pz(px)), (0, 1, 0), 1.8, 2, "#e4e6e6"))
    return s


def _arrondi_avant(x0, x1, y0, y1, r, n=6):
    """Contour en plan d'un panneau dont les deux arêtes verticales avant (côté y1) sont arrondies de rayon r."""
    import math
    pts = [[x0, y0], [x1, y0]]
    for cx, a0 in ((x1 - r, 0), (x0 + r, 90)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append([cx + r * math.cos(a), y1 - r + r * math.sin(a)])
    return pts


def lara(x0, y_mur):
    """Radiateur à inertie contre le mur y = y_mur (petit mur à droite de la porte), de x0 à x0 + 50 ; profondeur vers +y.

    Seuls L × H × P et la façade acier blanche viennent de la fiche. Le reste suit les radiateurs à inertie habituels
    (estimé) : façade à arêtes arrondies, caisson en retrait, grille de sortie d'air en haut et d'entrée en bas,
    commande sur le dessus à droite, écart au mur avec le support.
    """
    M, B, G, nom = LARA, "#f6f6f4", "#3c3f42", "Radiateur Lara 1000 W"
    nom2 = "Lara 1000 W"      # pièces qui gardent leur couleur dans Blender (les noms « Radiateur… » y sont laqués blancs)
    x1, z0, z1 = x0 + M["L"], M["bas"], M["bas"] + M["H"]
    yf, ep = y_mur + M["P"], 1.6                  # face avant, épaisseur de la façade
    yc0, yc1 = y_mur + 2.5, yf - ep               # caisson : de 2,5 cm du mur (support) à l'arrière de la façade
    s = [
        dict(_boite(nom + " (façade acier)", 0, 0, 0, 0, z0, z1, B), poly=_arrondi_avant(x0, x1, yc1, yf, 1.2)),
        _boite(nom + " (caisson)", x0 + 0.8, yc0, x1 - 0.8, yc1, z0, z1, "#eeeeec"),
        _boite(nom2 + " (support mural, estimé)", x0 + 6, y_mur, x1 - 6, yc0, z0 + 8, z1 - 8, "#c9cbcb"),
        _boite(nom2 + " (boîtier de commande, estimé)", x1 - 11, yc0 + 1, x1 - 0.8, yc1, z1, z1 + 0.5, "#e2e3e3"),
        _boite(nom2 + " (écran, estimé)", x1 - 9, yc1 - 4, x1 - 4, yc1 - 1.5, z1 + 0.5, z1 + 0.55, "#4a6d80"),
        _boite(nom2 + " (voyant)", x0 + 3, yf, x0 + 3.6, yf + 0.05, z1 - 4, z1 - 3.4, "#6fb38a"),
    ]
    # Grilles : fentes sombres sur le dessus (sortie d'air) et le dessous (entrée), entre les bords de la façade
    pas, xg0, xg1 = 2.4, x0 + 3, x1 - 13
    k = 0
    while xg0 + k * pas + 1.2 <= xg1:
        xa = xg0 + k * pas
        s.append(_boite(nom2 + " (grille haute)", xa, yc0 + 1.5, xa + 1.2, yc1 - 0.5, z1, z1 + 0.05, G))
        k += 1
    k = 0
    while x0 + 3 + k * pas + 1.2 <= x1 - 3:
        xa = x0 + 3 + k * pas
        s.append(_boite(nom2 + " (grille basse)", xa, yc0 + 1.5, xa + 1.2, yc1 - 0.5, z0 - 0.05, z0, G))
        k += 1
    return s


def chauffage(Z):
    sol = Z["solides"]
    ancien = next(o for o in sol if o["nom"] == "Radiateur SDB")
    x0, y_mur, x1, _ = _bornes(ancien)
    sol.remove(ancien)
    x_porte = min(_bornes(o)[0] for o in sol if o["nom"] == "Cloison SDB / entrée" and o["z0"] == 0 and _bornes(o)[0] > x0 - 20)
    A, B = flobain(x0, y_mur), lara(x0, y_mur)
    for o in A:
        o["chauffage"] = "A"
    for o in B:
        o["chauffage"] = "B"
    sol.extend(A)                               # option A dans la scène (et donc dans Blender) ; B posée par la page
    Z["zone"]["chauffage"] = {
        "A": {"titre": "Sèche-serviettes", "sous": "Noirot Flobain II 750 W", "solides": A,
              "texte": f"50 × 140 cm, 8,6 cm du mur (catalogue Noirot), bas à {FLOBAIN['bas']:g} cm (supposé). "
                       f"Sur le petit mur, à la place de l'ancien radiateur : 9 cm jusqu'à la porte ouverte.",
              "prix": "prix non relevé (fiche Leroy Merlin illisible pour moi)"},
        "B": {"titre": "Radiateur", "sous": "Bestherm Lara 1000 W", "solides": B,
              "texte": f"50 × 60 × 12 cm (fiche Leroy Merlin), bas à {LARA['bas']:g} cm. Sur le petit mur, à la place de "
                       f"l'ancien radiateur : contre le mur droit d'un côté, 9 cm jusqu'à la porte de l'autre "
                       f"(la notice du même fabricant demande 25 cm de chaque côté).",
              "prix": "prix non relevé (fiche Leroy Merlin illisible pour moi)"},
    }
    # L'ancien radiateur disparaît dans les deux options : on ne garde que sa largeur mesurée (50), pour mémoire.
    # (Ainsi la zone ne dépend pas de la version de ses cotes dans la maquette complète.)
    P = Z["parametres"]
    P[:] = [p for p in P if p["nom"] not in ("radiateur_hauteur", "radiateur_bas", "radiateur_epaisseur")]
    i = next(k for k, p in enumerate(P) if p["nom"] == "radiateur_largeur")
    P[i]["note"] = "Ancien radiateur (largeur mesurée), remplacé dans la zone par l'option A ou B"
    for k, (nom, val, origine, note) in enumerate([
        ("flobain_largeur", 50, "projet", "Option A, Noirot Flobain II 750 W : catalogue Noirot 2026"),
        ("flobain_hauteur", 140, "projet", "Catalogue Noirot 2026 (1400 mm)"),
        ("flobain_epaisseur", 8.6, "projet", "Installé au mur avec ses pattes (catalogue)"),
        ("flobain_bas", FLOBAIN["bas"], "proxy", "Sol → bas du sèche-serviettes, supposé ; tubes et boîtier relevés sur la photo"),
        ("lara_largeur", 50, "projet", "Option B, Bestherm Lara 1000 W : fiche Leroy Merlin « 50 x60 x12 cm »"),
        ("lara_hauteur", 60, "projet", "Fiche Leroy Merlin"),
        ("lara_epaisseur", 12, "projet", "Fiche Leroy Merlin"),
        ("lara_bas", LARA["bas"], "proxy", "Minimum de la notice Milla du même fabricant (250 mm), pas de notice Lara trouvée"),
    ]):
        P.insert(i + 1 + k, {"section": "salle_de_bain", "nom": nom, "valeur": val, "origine": origine, "note": note})
    for c in Z["controles"]:
        if c["quoi"].startswith("Espace libre entre la porte"):
            c["quoi"] += " (option A, porte fermée)"
    Z["controles"].append({"quoi": "Radiateur Lara : dégagement côté porte, porte fermée (notice Milla : 25)", "modele": round(x0 - x_porte, 1), "mesure": None})
