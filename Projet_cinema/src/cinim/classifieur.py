from typing import List, Dict, Set
import pandas as pd
import re

class Tache:
    def __init__(self, id: str, nom: str, durée: int,
                 prérequis: List[str] = None,
                 config_lien_debut: Dict[str, int] = None,
                 config_lien_fin: Dict[str, int] = None
                ):
        self.id = id
        self.nom = nom
        self.durée = durée
        self.prérequis = prérequis if prérequis is not None else []
        self.config_lien_debut = config_lien_debut if config_lien_debut is not None else {}
        self.config_lien_fin = config_lien_fin if config_lien_fin is not None else {}

def parse_link_config(config_str: str) -> Dict[str, int]:
    config = {}
    if pd.isna(config_str) or not config_str.strip():
        return config

    pairs = config_str.split(',')
    for pair in pairs:
        parts = pair.strip().split(':')
        if len(parts) == 2:
            task_id = parts[0].strip().upper()
            try:
                delay = int(parts[1].strip())
                config[task_id] = delay
            except ValueError:
                pass
    return config

def tableau_vers_taches(df: pd.DataFrame) -> List[Tache]:
    taches = []
    idvalide = re.compile(r'^[A-Z]+$')

    df = df.rename(columns={
        'Tâche': 'id',
        'Nature': 'nom',
        'Durée': 'durée',
        'Prérequis': 'prérequis_simple',
        'durée_add_début': 'config_debut_str',
        'durée_add_fin': 'config_fin_str'
    })

    for _, row in df.iterrows():
        id_tache = str(row.get('id', '')).strip().upper()
        if not idvalide.match(id_tache):
            continue

        nom_tache = str(row.get('nom', '')).strip()
        if not (isinstance(nom_tache, str) and nom_tache.strip() != ""):
            continue

        try:
            duree = int(row.get('durée', 0))
        except (ValueError, TypeError):
            continue

        prerequis_simple_str = str(row.get('prérequis_simple', "")).strip()
        liste_ids_prerequis: Set[str] = set()
        if prerequis_simple_str and prerequis_simple_str != "-":
            simple_prereqs = re.split(r'\s+et\s+|,|\s+', prerequis_simple_str)
            for prereq_id in simple_prereqs:
                prereq_id = prereq_id.strip().upper()
                if idvalide.match(prereq_id):
                    liste_ids_prerequis.add(prereq_id)

        config_debut_str = str(row.get('config_debut_str', ''))
        cfg_lien_debut = parse_link_config(config_debut_str)

        config_fin_str = str(row.get('config_fin_str', ''))
        cfg_lien_fin = parse_link_config(config_fin_str)

        for p_id in cfg_lien_debut.keys():
            liste_ids_prerequis.add(p_id)
        for p_id in cfg_lien_fin.keys():
            liste_ids_prerequis.add(p_id)

        tache = Tache(id=id_tache, nom=nom_tache, durée=duree,
                      prérequis=sorted(list(liste_ids_prerequis)),
                      config_lien_debut=cfg_lien_debut,
                      config_lien_fin=cfg_lien_fin)
        taches.append(tache)
    return taches

def construire_graphe(taches: List[Tache]) -> dict:
    graphe = {t.id: {"prérequis": [], "successeurs": []} for t in taches}
    ids_valides = set(graphe.keys())

    for t in taches:
        for prereq_id in t.prérequis:
            if prereq_id not in ids_valides:
                continue

            if t.id not in graphe[prereq_id]["successeurs"]:
                graphe[prereq_id]["successeurs"].append(t.id)

            if prereq_id not in graphe[t.id]["prérequis"]:
                graphe[t.id]["prérequis"].append(prereq_id)
    return graphe

def tri_topologique(graphe: dict) -> List[List[str]]:
    in_degree = {t: 0 for t in graphe}
    for tache_id in graphe:
        for succ_id in graphe[tache_id]["successeurs"]:
            if succ_id in in_degree:
                 in_degree[succ_id] += 1

    résultats: List[List[str]] = []
    utilisé: Set[str] = set()

    def backtrack(ordre_courant: List[str], current_in_degree: Dict[str, int]):
        if len(ordre_courant) == len(graphe):
            résultats.append(list(ordre_courant))
            return

        for t_id in sorted(graphe.keys()):
            if current_in_degree[t_id] == 0 and t_id not in utilisé:
                utilisé.add(t_id)
                ordre_courant.append(t_id)

                for succ_id in graphe[t_id]["successeurs"]:
                    if succ_id in current_in_degree:
                        current_in_degree[succ_id] -= 1

                backtrack(ordre_courant, current_in_degree)

                for succ_id in graphe[t_id]["successeurs"]:
                     if succ_id in current_in_degree:
                        current_in_degree[succ_id] += 1

                ordre_courant.pop()
                utilisé.remove(t_id)

    backtrack([], dict(in_degree))
    return résultats

def calculer_duree(ordre_lineaire: List[str], taches: List[Tache]) -> int:
    temps_fin = {t.id: 0 for t in taches}
    temps_debut = {t.id: 0 for t in taches}
    map_taches = {t.id: t for t in taches}

    for tache_id in ordre_lineaire:
        tache = map_taches[tache_id]

        contraintes_debut_tache = [0]

        for prereq_fs_id in tache.prérequis:
            delai_fs = tache.config_lien_fin.get(prereq_fs_id, 0)
            if prereq_fs_id not in tache.config_lien_debut:
                 contraintes_debut_tache.append(temps_fin[prereq_fs_id] + delai_fs)
            elif prereq_fs_id in tache.config_lien_fin:
                 contraintes_debut_tache.append(temps_fin[prereq_fs_id] + delai_fs)

        for prereq_ss_id, delai_ss in tache.config_lien_debut.items():
            if prereq_ss_id in tache.prérequis:
                 contraintes_debut_tache.append(temps_debut[prereq_ss_id] + delai_ss)

        debut = max(contraintes_debut_tache) if contraintes_debut_tache else 0

        temps_debut[tache_id] = debut
        temps_fin[tache_id] = debut + tache.durée

    return max(temps_fin.values()) if temps_fin else 0

def generer_planning(ordre_lineaire: List[str], taches: List[Tache]) -> List[dict]:
    temps_fin = {t.id: 0 for t in taches}
    temps_debut = {t.id: 0 for t in taches}
    planning = []
    map_taches = {t.id: t for t in taches}

    for tache_id in ordre_lineaire:
        tache = map_taches[tache_id]

        contraintes_debut_tache = [0]

        for prereq_fs_id in tache.prérequis:
            delai_fs = tache.config_lien_fin.get(prereq_fs_id, 0)
            if prereq_fs_id not in tache.config_lien_debut:
                 contraintes_debut_tache.append(temps_fin[prereq_fs_id] + delai_fs)
            elif prereq_fs_id in tache.config_lien_fin:
                 contraintes_debut_tache.append(temps_fin[prereq_fs_id] + delai_fs)

        for prereq_ss_id, delai_ss in tache.config_lien_debut.items():
            if prereq_ss_id in tache.prérequis:
                 contraintes_debut_tache.append(temps_debut[prereq_ss_id] + delai_ss)

        debut = max(contraintes_debut_tache) if contraintes_debut_tache else 0
        fin = debut + tache.durée

        temps_debut[tache_id] = debut
        temps_fin[tache_id] = fin

        planning.append({
            "id": tache.id,
            "nom": tache.nom,
            "début": debut,
            "fin": fin,
            "durée": tache.durée
        })

    planning.sort(key=lambda x: (x["début"], x["fin"]))
    return planning
