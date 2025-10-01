import pytest
from cinim.classifieur import Tache, calculer_duree

def test_calculer_duree_basique():
    taches = [
        Tache(id='A', nom='Tâche A', durée=2),
        Tache(id='B', nom='Tâche B', durée=3, config_lien_fin={'A': 1}),
        Tache(id='C', nom='Tâche C', durée=1, config_lien_fin={'A': 0}),
        Tache(id='D', nom='Tâche D', durée=2, config_lien_fin={'B': 0, 'C': 0})
    ]

    for t in taches:
        prereqs = set(t.config_lien_fin) | set(t.config_lien_debut)
        t.prérequis = sorted(list(prereqs))

    ordre = ['A', 'B', 'C', 'D']
    durée_totale = calculer_duree(ordre, taches)

    assert isinstance(durée_totale, int)
    assert durée_totale == 8

def test_calculer_duree_ordre_non_optimal():
    taches = [
        Tache(id='A', nom='Tâche A', durée=2),
        Tache(id='B', nom='Tâche B', durée=3, config_lien_fin={'A': 1}),
        Tache(id='C', nom='Tâche C', durée=1, config_lien_fin={'A': 0}),
        Tache(id='D', nom='Tâche D', durée=2, config_lien_fin={'B': 0, 'C': 0})
    ]

    for t in taches:
        prereqs = set(t.config_lien_fin) | set(t.config_lien_debut)
        t.prérequis = sorted(list(prereqs))

    ordre_alt = ['A', 'C', 'B', 'D']
    durée_alt = calculer_duree(ordre_alt, taches)
    assert durée_alt >= 8

def test_calculer_duree_vide():
    durée = calculer_duree([], [])
    assert durée == 0
