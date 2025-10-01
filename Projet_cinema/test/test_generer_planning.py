import pytest
from cinim.classifieur import Tache, generer_planning

def test_generer_planning():

    taches = [
        Tache(id="A", nom="Ecriture du scénario", durée=30,
                prérequis=[], config_lien_debut={}, config_lien_fin={}),
        Tache(id="B", nom="Casting", durée=12,
                prérequis=["A"], config_lien_debut={}, config_lien_fin={"A": 15}),
        Tache(id="C", nom="Choix du lieu de tournage", durée=8,
                prérequis=["A"], config_lien_debut={}, config_lien_fin={"A": 20}),
        Tache(id="D", nom="Découpage technique", durée=4,
                prérequis=["A", "C"], config_lien_debut={}, config_lien_fin={}),
        Tache(id="E", nom="Décors", durée=7,
                prérequis=["C", "D"], config_lien_debut={}, config_lien_fin={}),
        Tache(id="F", nom="Tournages extérieurs", durée=10,
                prérequis=["A", "B", "C", "D"], config_lien_debut={}, config_lien_fin={}),
        Tache(id="G", nom="Tournages intérieurs", durée=12,
                prérequis=["D", "E", "F"], config_lien_debut={}, config_lien_fin={}),
        Tache(id="H", nom="Synchronisation", durée=3,
                prérequis=["F", "G"], config_lien_debut={}, config_lien_fin={}),
        Tache(id="I", nom="Montage", durée=14,
                prérequis=["H"], config_lien_debut={}, config_lien_fin={}),
        Tache(id="J", nom="Son", durée=7,
                prérequis=["I", "H"], config_lien_debut={"I": 3}, config_lien_fin={}),
        Tache(id="K", nom="Mixage", durée=6,
                prérequis=["I", "J"], config_lien_debut={}, config_lien_fin={}),
        Tache(id="L", nom="Tirage", durée=1,
                prérequis=["K"], config_lien_debut={}, config_lien_fin={"K": 2})
    ]

    ordre = ['A', 'B', 'C']

    planning = generer_planning(ordre, taches)

    tA = next(p for p in planning if p['id'] == 'A')
    tB = next(p for p in planning if p['id'] == 'B')
    tC = next(p for p in planning if p['id'] == 'C')

    assert tA['début'] == 0
    assert tA['fin'] == 30 


    assert tB['début'] == 45  
    assert tB['fin'] == 45 + 12


    assert tC['début'] == 50  
    assert tC['fin'] == 50 + 8