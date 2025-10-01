import pytest
from typing import List
from cinim.classifieur import tri_topologique

def test_tri_topologique():
    graphe = {
        'A': {'prérequis': [], 'successeurs': ['B', 'C']},
        'B': {'prérequis': ['A'], 'successeurs': ['D']},
        'C': {'prérequis': ['A'], 'successeurs': ['D']},
        'D': {'prérequis': ['B', 'C'], 'successeurs': []},
        'E': {'prérequis': [], 'successeurs': []}
    }

    résultats = tri_topologique(graphe)

    assert isinstance(résultats, list)
    assert all(isinstance(ordre, list) for ordre in résultats)
    
    for ordre in résultats:

        assert set(ordre) == set(graphe.keys()), f"Ordre incomplet : {ordre}"

        position = {t: i for i, t in enumerate(ordre)}
        for tâche, infos in graphe.items():
            for successeur in infos['successeurs']:
                assert position[tâche] < position[successeur], (
                    f"Erreur dans l’ordre {ordre} : {tâche} vient après {successeur}"
                )

    premiers = set(ordre[0] for ordre in résultats)
    assert premiers <= {'A', 'E'}, f"Tâches en premier inattendues : {premiers}"
