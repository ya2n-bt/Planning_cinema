import pytest
from cinim.classifieur import Tache, construire_graphe

def test_construire_graphe():
    taches = [
        Tache(id='A', nom='Tâche A', durée=2),
        Tache(id='B', nom='Tâche B', durée=3, config_lien_fin={'A': 1}),
        Tache(id='C', nom='Tâche C', durée=1, config_lien_fin={'A': 0, 'B': 0}),
        Tache(id='D', nom='Tâche D', durée=4)
    ]

    for t in taches:
        t.prérequis = sorted(set(t.config_lien_debut) | set(t.config_lien_fin))

    graphe = construire_graphe(taches)

    assert isinstance(graphe, dict)
    assert set(graphe.keys()) == {'A', 'B', 'C', 'D'}

    assert graphe['A']['prérequis'] == []
    assert set(graphe['A']['successeurs']) == {'B', 'C'}

    assert graphe['B']['prérequis'] == ['A']
    assert graphe['B']['successeurs'] == ['C']

    assert sorted(graphe['C']['prérequis']) == ['A', 'B']
    assert graphe['C']['successeurs'] == []

    assert graphe['D']['prérequis'] == []
    assert graphe['D']['successeurs'] == []
