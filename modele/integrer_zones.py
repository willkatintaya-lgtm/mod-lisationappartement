#!/usr/bin/env python3
"""Report, dans la maquette complète, de ce qui a été retenu dans les zones isolées (kitchenette, lavabo, douche).

Chaque zone a été travaillée à part (modele/zones.py et ses modules zone_*.py). Ici, la scène complète reprend telle quelle
la géométrie finale de chaque zone : dans l'emprise de la zone, les équipements de la maquette de départ sont remplacés par
ceux de la zone ; les murs, le sol et la dalle restent ceux de la maquette, sauf les murs que la zone a corrigés.
Les choix encore ouverts dans une zone restent des options de la scène (solides marqués « option ») : la page en montre une
par groupe, au choix ; Blender, le plan et l'IFC posent l'option par défaut.

Appelé par generer.py quand la variante déclare des zones (clé « zones » de modele/variantes/NOM.yaml).
"""
import json
import re

import zones as Zs

STRUCTURE = ("mur", "dalle", "sol", "debattement", "porte")   # jamais remplacés par une zone, sauf MURS_CORRIGES
# Murs que la zone a corrigés : nom dans la maquette de départ → début du nom dans la zone
ETIQUETTES = {"capot_ferme": "Capot du mini-four, table dessous", "rangement_haut": "Rangement haut"}   # noms courts, pour le plan
MECANISMES = {"colonne_four": "capot"}   # familles d'options qui sont les états d'un même meuble : un bouton de mécanisme dans la page
MURS_CORRIGES = {"lavabo": {"Muret douche (côté)": "Cloison douche (côté lavabo)"}}


def zone_finale(D, cle, defs):
    """La zone telle que sa page la montre : découpe de zones.py, puis ce que le module de la zone y change."""
    Z = json.loads(json.dumps(Zs.decouper(D, cle, defs[cle])))
    if cle == "lavabo":
        import zone_lavabo
        Z = zone_lavabo.ajuster(Z)
    elif cle == "kitchenette":
        import zone_kitchenette
        Z, _ = zone_kitchenette.ajuster(Z)
    return Z


def integrer(D, declarees):
    """D : la scène complète de départ (laissée intacte). declarees : {clé de zone: {page, ouvert}} de la variante.
    Rend la scène complète avec les zones reportées, et les murs corrigés {nom: polygone}."""
    defs = Zs.zones(D)
    S = [dict(o) for o in D["solides"]]
    P = [dict(p) for p in D["parametres"]]
    C = [dict(c) for c in D["controles"]]
    cotes = [dict(c) for c in D["cotes3d"]]
    agencement = [dict(u) for u in D.get("agencement") or []]
    options, liens, murs, porte = [], [], {}, None
    depart = {(p["section"], p["nom"]): p for p in D["parametres"]}
    for cle, decl in declarees.items():
        z = defs[cle]
        Z = zone_finale(D, cle, defs)
        prefixe = lambda k: f"{cle}_{k}"
        tranche = decl.get("tranche") or {}   # choix arrêtés depuis : {titre du groupe: clé de l'option retenue}
        if cle == "lavabo" and tranche.get("Lavabo"):   # lavabo retenu : les pièces que la page de la zone pose pour cette option (modele/lavabo_retenu.js)
            f = Zs.BASE / "zones" / "lavabo" / "lavabo_retenu.json"
            if not f.exists():
                print("Lavabo retenu : sorties/…/zones/lavabo/lavabo_retenu.json manque (node modele/lavabo_retenu.js) ; la vasque actuelle reste dans la maquette")
            else:
                r = json.loads(f.read_text())
                if r["option"] != tranche["Lavabo"]:
                    raise SystemExit(f"Lavabo retenu : le fichier contient l'option {r['option']}, la variante demande {tranche['Lavabo']} (relancer modele/lavabo_retenu.js)")
                ancien = re.compile(r"^(Plan du lavabo|Vasque|Bonde|Robinet lavabo|Siphon lavabo)")
                Z["solides"] = [o for o in Z["solides"] if not ancien.match(o["nom"])] + r["solides"]
        # 1. Équipements : ceux de la zone remplacent ceux de la maquette de départ dans son emprise
        S = [o for o in S if o["cat"] in STRUCTURE or o["cat"] == "agencement" or o.get("zone") or not Zs.dedans(Zs.centre(o), z["garde"])]
        for o in Z["solides"]:
            if o["cat"] in STRUCTURE:
                continue
            o = dict(o, zone=cle)
            if o.get("option"):
                o["option"] = prefixe(o["option"])
            if o.get("chauffage"):
                o["option"] = prefixe("chauffage_" + o.pop("chauffage"))
            S.append(o)
        # 2. Murs corrigés par la zone
        for ancien, nouveau in MURS_CORRIGES.get(cle, {}).items():
            m = next(o for o in Z["solides"] if o["cat"] == "mur" and o["nom"].startswith(nouveau))
            S = [o for o in S if not (o["cat"] == "mur" and o["nom"] == ancien)] + [dict(m, zone=cle)]
            murs[ancien] = m["poly"]
        # 3. Options encore ouvertes : groupes de la zone, clés préfixées pour rester uniques dans la scène complète
        for g in Z["zone"].get("options") or []:
            if g["titre"] in tranche:   # plus une option : seuls les solides de l'option retenue restent, sans marquage
                cles = {prefixe(c["cle"]) for c in g["choix"]}
                retenue = prefixe(tranche[g["titre"]])
                if retenue not in cles:
                    raise SystemExit(f"Zone {cle} : option inconnue pour « {g['titre']} » : {tranche[g['titre']]}")
                S = [({k: v for k, v in o.items() if k != "option"} if o.get("option") == retenue else o) for o in S if o.get("option") not in cles - {retenue}]
                continue
            options.append(dict(g, zone=cle, defaut=prefixe(g["defaut"]), choix=[dict(c, cle=prefixe(c["cle"])) for c in g["choix"]]))
        ch = Z["zone"].get("chauffage")
        if ch:   # zone lavabo : l'option A est dans la scène de la zone, l'option B dans sa description
            en_scene = {o["option"] for o in S if o.get("zone") == cle and o.get("option")}
            for k, c in ch.items():
                if prefixe("chauffage_" + k) not in en_scene:
                    S += [dict({kk: v for kk, v in o.items() if kk != "chauffage"}, zone=cle, option=prefixe("chauffage_" + k)) for o in c["solides"]]
            options.append({"zone": cle, "titre": "Chauffage de la salle de bain", "sans": "Sans", "defaut": prefixe("chauffage_A"),
                            "choix": [{"cle": prefixe("chauffage_" + k), "nom": f"{k} · {c['titre']}", "texte": f"{c['titre']}, {c['sous']} : {c['texte']}"} for k, c in ch.items()]})
        if Z["zone"].get("porte"):
            porte = Z["zone"]["porte"]
        # 4. Rangements et meubles de projet de la zone (kitchenette) : mêmes cartes que les rangements de la maquette
        for u in Z.get("agencement") or []:
            agencement.append(dict(u, zone=cle, **({"etiquette": ETIQUETTES[u["cle"]]} if u["cle"] in ETIQUETTES else {}),
                                   **({"mecanisme": MECANISMES[u["famille"]]} if u.get("famille") in MECANISMES else {})))
        # 5. Cotes du modèle : la zone ajoute, annote ou retire des cotes de ses sections
        dans_zone = {(p["section"], p["nom"]): p for p in Z["parametres"]}
        retirees = {k for k in depart if k[0] in z["sections"] and k[0] != "general" and k not in dans_zone}
        P = [p for p in P if (p["section"], p["nom"]) not in retirees]
        for i, p in enumerate(P):
            k = (p["section"], p["nom"])
            if k in dans_zone and k in depart and dans_zone[k] != depart[k]:
                P[i] = dict(dans_zone[k])
        connues = {(p["section"], p["nom"]) for p in P}
        for k, p in dans_zone.items():
            if k not in depart and k not in connues:
                i = max((j for j, q in enumerate(P) if q["section"] == p["section"]), default=len(P) - 1)
                P.insert(i + 1, dict(p))
                connues.add(k)
        # 6. Écarts au relevé : ceux de la zone complètent ou précisent ceux de la maquette
        for c in Z["controles"]:
            if any(q["quoi"] == c["quoi"] for q in C):
                continue
            i = next((k for k, q in enumerate(C) if c["quoi"].startswith(q["quoi"])), None)
            if i is None:
                C.append(dict(c))
            else:
                C[i] = dict(c)
        # 7. Mesures affichées dans la 3D : dans l'emprise de la zone, celles de la zone
        lim = z["garde"] + z["sol"]
        cotes = [c for c in cotes if not (Zs.dedans(c["a"], lim, 12) and Zs.dedans(c["b"], lim, 12))] + [dict(c) for c in Z["cotes3d"]]
        liens.append({"cle": cle, "titre": Z["titre"].replace(", isolée", "").replace(", isolé", ""), "page": decl.get("page"), "ouvert": decl.get("ouvert") or []})
    vues, uniques = set(), []
    for c in cotes:
        k = json.dumps([c["a"], c["b"], c["t"]])
        if k not in vues:
            vues.add(k)
            uniques.append(c)
    R = dict(D, solides=S, parametres=P, controles=C, cotes3d=uniques, agencement=agencement,
             options=options, porte_douche=porte, zones=liens)
    return R, murs


def par_defaut(S, options):
    """Les solides de la scène quand chaque groupe d'options est à son choix par défaut (plan, IFC)."""
    retenues = {g["defaut"] for g in options}
    return [o for o in S if not o.get("option") or o["option"] in retenues]
