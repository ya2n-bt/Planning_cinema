import pytest
import pandas as pd
from cinim.classifieur import tableau_vers_taches, Tache

def test_tableau_vers_taches():
    df = pd.DataFrame([
        {"id": "A", "nom": "Préparer caméra", "durée": 2, "prérequis": "", "config_debut_str": "", "config_fin_str": ""},
        {"id": "B", "nom": "Filmer scène 1", "durée": 3, "prérequis": "A", "config_debut_str": "A:0", "config_fin_str": "A:1"},
        {"id": "C", "nom": "Filmer scène 2", "durée": 4, "prérequis": "A,B", "config_debut_str": "", "config_fin_str": "B:0"},
        {"id": "D", "nom": "Contrôle son", "durée": 1, "prérequis": "", "config_debut_str": "", "config_fin_str": ""}
    ])

    taches = tableau_vers_taches(df)

    assert isinstance(taches, list)
    assert all(isinstance(t, Tache) for t in taches)
    assert len(taches) == 4

    ids = [t.id for t in taches]
    assert 'A' in ids
    assert 'B' in ids
    assert 'C' in ids
    assert 'D' in ids
    assert 'E' not in ids
    assert 'F' not in ids
    assert '123' not in ids

    tA = next(t for t in taches if t.id == 'A')
    assert tA.nom == 'Préparer caméra'
    assert tA.durée == 2
    assert tA.config_lien_debut == {}
    assert tA.config_lien_fin == {}

    tB = next(t for t in taches if t.id == 'B')
    assert tB.durée == 3
    assert tB.config_lien_debut == {'A': 0}
    assert tB.config_lien_fin == {'A': 1}

    tC = next(t for t in taches if t.id == 'C')
    assert tC.config_lien_debut == {}
    assert tC.config_lien_fin == {'B': 0}

    tD = next(t for t in taches if t.id == 'D')
    assert tD.config_lien_debut == {}
    assert tD.config_lien_fin == {}
