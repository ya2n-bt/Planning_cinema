from cinim.classifieur import *
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt
import pandas as pd
import subprocess
from typing import List

console = Console()
unite_temps = ""

def ajouter_tache_manuellement(taches_existantes):
    while True:
        id_tache = Prompt.ask("Entrez l'ID de la tâche (lettre unique)").upper()
        if len(id_tache) != 1 or not id_tache.isalpha():
            console.print("[bold red]Erreur : l'ID doit être une lettre unique (ex: A, B, C)[/bold red]")
            continue
        if any(t.id == id_tache for t in taches_existantes):
            console.print(f"[bold red]Erreur : l'ID '{id_tache}' est déjà utilisé.[/bold red]")
            continue
        break

    nom_tache = Prompt.ask("Entrez le nom de la tâche")
    try:
        durée_tache = int(Prompt.ask(f"Entrez la durée de la tâche (en {unite_temps})", default="0"))
    except ValueError:
        console.print("[bold red]Erreur : la durée doit être un nombre entier.[/bold red]")
        return None

    prerequis_str = Prompt.ask("Entrez les prérequis (ID séparés par des espaces, optionnel)", default="")
    prerequis = prerequis_str.split() if prerequis_str else []

    while True:
        lien_ss_str = Prompt.ask("Entrez les liens Start-Start (SS) au format 'ID:Décalage' (ex: A:1 C:0), séparés par des espaces, ou vide")
        try:
            config_lien_ss = {}
            if lien_ss_str:
                for lien in lien_ss_str.split():
                    tache_id, decalage = lien.split(':')
                    if not tache_id.isalpha() or len(tache_id) != 1:
                        raise ValueError
                    config_lien_ss[tache_id.upper()] = int(decalage)
            break
        except:
            console.print("[bold red]Format invalide. Utilisez uniquement des 'ID:entier' (ex: A:0 B:2).[/bold red]")

    while True:
        lien_fs_str = Prompt.ask("Entrez les liens Finish-Start (FS) au format 'ID:Décalage' (ex: A:1 C:0), séparés par des espaces, ou vide")
        try:
            config_lien_fs = {}
            if lien_fs_str:
                for lien in lien_fs_str.split():
                    tache_id, decalage = lien.split(':')
                    if not tache_id.isalpha() or len(tache_id) != 1:
                        raise ValueError
                    config_lien_fs[tache_id.upper()] = int(decalage)
            break
        except:
            console.print("[bold red]Format invalide. Utilisez uniquement des 'ID:entier' (ex: A:0 B:2).[/bold red]")

    tache = Tache(
        id=id_tache,
        nom=nom_tache,
        durée=durée_tache,
        prérequis=prerequis,
        config_lien_debut=config_lien_ss,
        config_lien_fin=config_lien_fs
    )
    taches_existantes.append(tache)

    console.print(f"[bold green]Tâche ajoutée :[/bold green] {tache.nom} (ID: {tache.id})")
    afficher_tableau(taches_existantes)

    return tache


def afficher_tableau(taches):
    table = Table(title="Tâches importées")
    table.add_column("ID")
    table.add_column("Nom")
    table.add_column("Durée")
    table.add_column("Lien début")
    table.add_column("Lien fin")
    table.add_column("Prérequis")

    for tache in taches:
        lien_debut_str = ', '.join(f"{k}:{v}" for k, v in tache.config_lien_debut.items())
        lien_fin_str = ', '.join(f"{k}:{v}" for k, v in tache.config_lien_fin.items())
        prerequis_str = ', '.join(tache.prérequis)
        table.add_row(tache.id, tache.nom, str(tache.durée), lien_debut_str, lien_fin_str, prerequis_str)

    console.print(table)

def planning_croissant(planning):
    dernier_debut = -1
    dernier_fin = -1
    for tache in planning:
        if tache["début"] < dernier_debut or tache["fin"] < dernier_fin:
            return False
        dernier_debut = tache["début"]
        dernier_fin = tache["fin"]
    return True

def generer_planning_total(taches: List[Tache]):
    graphe = construire_graphe(taches)
    ordres = tri_topologique(graphe)
    if not ordres:
        return 0, []
    meilleure_duree = None
    meilleur_ordre = None
    for ordre in ordres:
        duree = calculer_duree(ordre, taches)
        if meilleure_duree is None or duree < meilleure_duree:
            meilleure_duree = duree
            meilleur_ordre = ordre
    planning = generer_planning(meilleur_ordre, taches)
    return meilleure_duree, planning

def afficher_planning(planning):
    table = Table(title="Planning")
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Nom", style="magenta")
    table.add_column(f"Début ({unite_temps})", justify="right", style="green")
    table.add_column(f"Fin ({unite_temps})", justify="right", style="red")
    for tache in planning:
        table.add_row(tache["id"], tache["nom"], str(tache["début"]), str(tache["fin"]))
    console.print(table)

def exporter_planning_en_latex(planning, nom_fichier="planning.tex"):
    contenu = r"""\documentclass{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{geometry}
\usepackage{longtable}
\geometry{margin=1in}
\title{Planning}
\begin{document}
\maketitle
\begin{longtable}{|c|l|c|c|}
\hline
\textbf{ID} & \textbf{Nom} & \textbf{Début (""" + f"{unite_temps}" + r""")} & \textbf{Fin (""" + f"{unite_temps}" + r""")} \\
\hline
\endfirsthead
"""
    for t in planning:
        contenu += f"{t['id']} & {t['nom']} & {t['début']} & {t['fin']} \\\\ \\hline\n"
    contenu += r"""\end{longtable}
\end{document}
"""
    with open(nom_fichier, "w", encoding="utf-8") as f:
        f.write(contenu)
    console.print(f"[bold green]Fichier LaTeX généré :[/bold green] {nom_fichier}")
    try:
        subprocess.run(["pdflatex", nom_fichier], check=True)
        console.print(f"[bold blue]PDF généré : {nom_fichier.replace('.tex', '.pdf')}[/bold blue]")
    except FileNotFoundError:
        console.print("[bold red]Erreur : pdflatex n'est pas installé ou pas dans le PATH.[/bold red]")
    except subprocess.CalledProcessError:
        console.print("[bold red]Erreur pendant la compilation LaTeX.[/bold red]")

def afficher_menu():
    global unite_temps
    unite_temps = Prompt.ask("Choisissez une unité de temps")
    choix = Prompt.ask("[bold green]Que voulez-vous faire ?[/bold green]", choices=["Manuel", "Importer CSV", "Quitter"])
    if choix == "Manuel":
        taches = []
        continuer = True
        while continuer:
            tache = ajouter_tache_manuellement(taches)
            if tache is None:
                console.print("[bold red]Erreur lors de l'ajout de la tâche.[/bold red]")
                break
            continuer = Prompt.ask("Voulez-vous ajouter une autre tâche ?", choices=["oui", "non"], default="non") == "oui"
        if taches:
            duree_totale, planning_total = generer_planning_total(taches)
            console.print(f"\n[bold yellow]Durée totale :[/bold yellow] {duree_totale} {unite_temps}")
            if planning_total:
                afficher_planning(planning_total)
                choix_export = Prompt.ask("Voulez-vous exporter le planning en PDF ?", choices=["oui", "non"], default="non")
                if choix_export == "oui":
                    exporter_planning_en_latex(planning_total)
            else:
                console.print("[bold red]Erreur : aucun planning généré.[/bold red]")
    elif choix == "Importer CSV":
        chemin_csv = Prompt.ask("Entrez le chemin du fichier CSV")
        try:
            df = pd.read_csv(chemin_csv)
            taches = tableau_vers_taches(df)
            afficher_tableau(taches)
            duree_totale, planning_total = generer_planning_total(taches)
            console.print(f"\n[bold yellow]Durée totale :[/bold yellow] {duree_totale} {unite_temps}")
            if planning_total:
                afficher_planning(planning_total)
                choix_export = Prompt.ask("Voulez-vous exporter le planning en PDF ?", choices=["oui", "non"], default="non")
                if choix_export == "oui":
                    exporter_planning_en_latex(planning_total)
            else:
                console.print("[bold red]Erreur : aucun planning généré.[/bold red]")
        except FileNotFoundError:
            console.print("[bold red]Fichier CSV introuvable.[/bold red]")
    elif choix == "Quitter":
        console.print("[bold blue]Au revoir ![/bold blue]")

if __name__ == "__main__":
    afficher_menu()
