from cinim.classifieur import *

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

graphe = construire_graphe(taches)

ordres_valides = tri_topologique(graphe)


ordre_choisi = ordres_valides[0]

print("Un des ordres topologiques valides trouvé :")
print(ordre_choisi)
print("-" * 30)

duree_totale = calculer_duree(ordre_choisi, taches)
planning = generer_planning(ordre_choisi, taches)

print(f"Durée totale minimale du projet : {duree_totale} jours\n")

print("Planning détaillé (ordonné par date de début) :")
for ligne in planning:
        print(f"    Tâche {ligne['id']} - {ligne['nom']}:")
        print(f"      Début à J+{ligne['début']}, Fin à J+{ligne['fin']} (Durée: {ligne['durée']}j)")