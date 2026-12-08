"""Zone lavabo : ce qui ne vaut que pour elle.

Appelé par zones.py pour la zone « lavabo » seulement :
  ajuster(Z)       corrige la scène de la zone d'après les constats du propriétaire (cloison au ras du plan,
                   grande étagère à la place des placards hauts, miroir plus bas, applique LED neuve, bonde décalée…),
                   avec les cotes, leur origine et les écarts au relevé ;
  injecter(html)   ajoute à la page le panneau « Lavabo » (options A et B, essais de vasques et de dessous)
                   et les réglages de page qu'il demande.

La maquette complète (generer.py) n'est pas modifiée : ces choix restent dans la zone tant qu'ils ne sont pas validés.
Les fichiers du panneau sont dans modele/zone_lavabo/ (options.js, options.css, panneau.html, meta.html),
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
             '<span class="sous" id="lp-resultat"></span>\n      </div>\n' + lire("panneau.html"))
    # Réglages de page : la coupe ne touche que les murs (le plan, l'étagère et le mobilier restent entiers),
    # case « Miroir et étagère », matériau transparent
    html = r('    o.cat === "vitre"', '    o.cat === "transparent" ? new THREE.MeshLambertMaterial({ color: o.couleur, transparent: true, opacity: 0.25, depthWrite: false }) :\n    o.cat === "vitre"')
    html = r('      if (o.z0 >= coupe) continue;\n      const m = new THREE.Mesh(prisme(etirer(u, o.poly), o.z0, Math.min(o.z1, coupe)), materiau(o));',
             '      const m = new THREE.Mesh(prisme(etirer(u, o.poly), o.z0, o.z1), materiau(o));')
    html = r('const coupe = +$("coupe").value, avecEquip = $("equipements").checked;',
             'const coupe = +$("coupe").value, avecEquip = $("equipements").checked, avecHauts = !$("hauts") || $("hauts").checked;')
    html = r('    if (!sol && o.z0 >= coupe) continue;\n',
             '    const coupeO = ["mur", "porte", "vitre"].includes(o.cat) ? coupe : Infinity;   // la coupe ne touche que les murs\n'
             '    if (!sol && o.z0 >= coupeO) continue;\n'
             '    if (o.cat === "mobilier" && o.z0 >= 95 && !avecHauts) continue;   // miroir, réglette, étagère\n')
    html = r('const z1 = sol ? o.z1 : Math.min(o.z1, coupe);', 'const z1 = sol ? o.z1 : Math.min(o.z1, coupeO);')
    html = r('$("equipements").onchange = construireFixe;\n', '$("equipements").onchange = construireFixe;\n$("hauts").onchange = construireFixe;\n')
    html = r('function majCoupeMob() { coupeMob.constant = (interieur ? D.H + 50 : +$("coupe").value) / 100; }',
             'function majCoupeMob() { coupeMob.constant = (D.H + 50) / 100; }   // le mobilier n\'est plus coupé avec les murs')
    html = r("\n// =================================================================== démarrage\n",
             "\n" + lire("options.js").replace("</script", "<\\/script") + "\n// =================================================================== démarrage\n")
    return html
