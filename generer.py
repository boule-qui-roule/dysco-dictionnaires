#!/usr/bin/env python3
"""Fait les dictionnaires à télécharger dans Dysco, à partir des dictionnaires FreeDict au format dictd.

    generer.py es=spa de=deu it=ita

Chaque argument donne le code de la langue dans Dysco, puis dans FreeDict. Les paquets Debian
dict-freedict-fra-XXX et dict-freedict-XXX-fra doivent être déballés dans le dossier `sources`.
Résultat : une archive `2024.11.01/fr-XX.zip` par langue, avec un fichier par sens et sa licence.

Dans un fichier, une ligne par mot, « mot|traduction|traduction », la plus probable d'abord. Une traduction est d'autant
plus probable qu'elle sert à plusieurs sens du mot, qu'elle y est citée tôt, et que l'autre sens la donne aussi.
Les couples de `courants`, écrits à la main, passent devant.
"""

import gzip
import hashlib
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

CHIFFRES = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
TRADUCTIONS_GARDEES = 6
MOTS_AU_PLUS = 4
# À 0, tous les sens d'un mot se valent ; à 1, le deuxième vaut moitié moins que le premier.
ORDRE = 0.5
# Le poids ajouté à un couple écrit à la main : assez pour passer devant tous les autres.
COURANT = 100
FRANCAIS = "fra"
# Toujours la même date dans l'archive : les mêmes sources donnent le même fichier, donc la même somme de contrôle.
DATE = (2024, 11, 1, 0, 0, 0)
DOSSIER = Path("2024.11.01")


def nombre(texte):
    total = 0
    for c in texte:
        total = total * 64 + CHIFFRES.index(c)
    return total


def articles(chemin):
    contenu = gzip.open(f"{chemin}.dict.dz").read()
    vus = set()
    with open(f"{chemin}.index", encoding="utf-8") as index:
        for ligne in index:
            mot, debut, taille = ligne.rstrip("\n").split("\t")[:3]
            place = (nombre(debut), nombre(taille))
            # En-tête du dictionnaire, ou article déjà lu sous une autre écriture.
            if mot.startswith("00") or place in vus:
                continue
            vus.add(place)
            yield contenu[place[0] :][: place[1]].decode("utf-8")


def sens(article):
    """Les traductions de chaque sens. Les définitions, sur les lignes suivantes, sont laissées."""
    lignes = article.split("\n")
    # Le premier sens n'a pas toujours de numéro. « comer 2. » vaut pour les sens 1 et 2.
    retenues = lignes[1:2] + [ligne for ligne in lignes[2:] if re.match(r"\d+\. .", ligne)]
    for ligne in retenues:
        ligne = re.sub(r"^\d+\. ", "", re.sub(r" \d+\.\s*$", "", ligne))
        yield [" ".join(t.split()) for t in ligne.split(",")]


def utile(mot):
    """Un mot ou une courte expression. Ni abréviation, ni affixe, ni explication."""
    return (
        mot
        and len(mot.split()) <= MOTS_AU_PLUS
        and not re.search(r"[|()\[\]<>\d/;:…]|\.|^[-’']|[-’']$", mot)
    )


def lire(source, cible):
    """Le poids de chaque couple, dans le sens [source] vers [cible]."""
    poids = defaultdict(float)
    index = next(Path("sources").glob(f"**/freedict-{source}-{cible}.index"), None)
    if not index:
        print(f"Pas de dictionnaire {source}-{cible} : l'autre sens sert pour les deux")
        return poids
    for article in articles(index.with_suffix("")):
        mot = re.sub(r"\s*(/[^/]*/\s*)*(<[^>]*>)?\s*$", "", article.split("\n")[0]).strip()
        for numero, traductions in enumerate(sens(article), start=1):
            for rang, traduction in enumerate(traductions, start=1):
                if utile(mot) and utile(traduction):
                    poids[mot, traduction] += 1 / rang / numero**ORDRE
    return poids


def ecrire(couples):
    """Les lignes d'un fichier, d'après le poids des couples."""
    # À poids égal, le mot le plus courant passe devant : il a plus de sens, donc plus de traductions.
    richesse = Counter(traduction for _, traduction in couples)
    mots = defaultdict(list)
    for (mot, traduction), poids in couples.items():
        mots[mot].append((-poids, -richesse[traduction], traduction))
    return "".join(
        "|".join([mot, *(t for *_, t in sorted(mots[mot])[:TRADUCTIONS_GARDEES])]) + "\n" for mot in sorted(mots)
    )


def main():
    DOSSIER.mkdir(exist_ok=True)
    licence = Path("LICENCE.txt").read_text(encoding="utf-8")
    for argument in sys.argv[1:]:
        code, freedict = argument.split("=")
        couples = lire(FRANCAIS, freedict)
        for (mot, traduction), poids in lire(freedict, FRANCAIS).items():
            couples[traduction, mot] += poids
        for ligne in Path(f"courants/{code}.txt").read_text(encoding="utf-8").splitlines():
            if not ligne.startswith("#"):
                couples[tuple(ligne.split("|"))] += COURANT
        envers = {(b, a): poids for (a, b), poids in couples.items()}
        fichiers = {f"fr-{code}.txt": ecrire(couples), f"{code}-fr.txt": ecrire(envers), "LICENCE.txt": licence}
        chemin = DOSSIER / f"fr-{code}.zip"
        with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for nom, texte in fichiers.items():
                archive.writestr(zipfile.ZipInfo(nom, DATE), texte, zipfile.ZIP_DEFLATED, 9)
                if nom != "LICENCE.txt":
                    print(f"{nom} : {texte.count(chr(10))} mots")
        somme = hashlib.sha256(chemin.read_bytes()).hexdigest()
        print(f"{chemin} : {chemin.stat().st_size} octets, SHA-256 {somme}")


if __name__ == "__main__":
    main()
