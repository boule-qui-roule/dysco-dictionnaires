"""Prépare les composants que Dysco télécharge : la note de prononciation, la lecture d'une photo et les vraies voix.

    python3 composants.py sherpa-onnx-zipa-….tar.bz2 rapidocr-….whl dossier-des-vraies-voix Apache-2.0.txt

Les archives sont écrites dans « composants », à la date du jour. Le programme affiche leur
taille et leur somme SHA-256, à recopier dans PaquetsDeComposants.kt. Les mêmes sources donnent les mêmes fichiers.
"""

import csv
import datetime
import hashlib
import re
import sys
import tarfile
import zipfile
from pathlib import Path

SORTIE = Path(__file__).resolve().parent / "composants" / datetime.date.today().isoformat()

LICENCE_PRONONCIATION = """Modèle ZIPA (Zhu et collaborateurs), converti par le projet sherpa-onnx.
Licence CC BY 4.0 : https://creativecommons.org/licenses/by/4.0/deed.fr
Source : https://github.com/k2-fsa/sherpa-onnx/releases/tag/asr-models
Fichiers repris sans changement, sous d'autres noms.
"""

LICENCE_LECTURE = """Modèles PP-OCRv6 « small » de PaddleOCR (PaddlePaddle), au format ONNX du projet RapidOCR.
Source : https://pypi.org/project/rapidocr/
Fichiers repris sans changement, sous d'autres noms. Licence Apache 2.0 :

"""

LICENCE_VOIX = """Mots anglais dits par de vraies personnes, venus de Wikimedia Commons (Lingua Libre, Shtooka et autres).
Sons réduits et convertis en Opus. L'auteur, la licence et la page d'origine de chacun sont dans liste.tsv.
Les sons sous licence CC BY-SA gardent cette licence, conversion comprise.
"""

LICENCES_ADMISES = re.compile(r"Public domain|CC0|CC BY(-SA)? [234]\.\d( \w+)?")


def ecrire(nom: str, fichiers: dict[str, bytes]) -> None:
    """Écrit une archive toujours identique : ordre, dates et droits fixes."""
    SORTIE.mkdir(parents=True, exist_ok=True)
    chemin = SORTIE / nom
    with zipfile.ZipFile(chemin, "w") as archive:
        for interne, contenu in sorted(fichiers.items()):
            entree = zipfile.ZipInfo(interne)
            entree.external_attr = 0o644 << 16
            # Un son Opus est déjà compressé.
            sans = interne.endswith(".ogg")
            entree.compress_type = zipfile.ZIP_STORED if sans else zipfile.ZIP_DEFLATED
            archive.writestr(entree, contenu, compresslevel=None if sans else 9)
    octets = chemin.read_bytes()
    print(f"{nom}\t{len(octets)}\t{hashlib.sha256(octets).hexdigest()}")


def prononciation(source: Path) -> dict[str, bytes]:
    fichiers = {"LICENCE.txt": LICENCE_PRONONCIATION.encode()}
    with tarfile.open(source) as archive:
        for entree in archive:
            nom = Path(entree.name).name
            if entree.isfile() and (nom.endswith(".onnx") or nom == "tokens.txt"):
                nom = "model.onnx" if nom.endswith(".onnx") else nom
                assert nom not in fichiers, nom
                fichiers[nom] = archive.extractfile(entree).read()
    assert len(fichiers) == 3
    return fichiers


def lecture(source: Path, apache: Path) -> dict[str, bytes]:
    fichiers = {"LICENCE.txt": LICENCE_LECTURE.encode() + apache.read_bytes()}
    with zipfile.ZipFile(source) as archive:
        for nom in archive.namelist():
            trouve = re.fullmatch(r"rapidocr/models/.*_(det|rec)_small\.onnx", nom)
            if trouve:
                court = {"det": "zones.onnx", "rec": "texte.onnx"}[trouve[1]]
                assert court not in fichiers, nom
                fichiers[court] = archive.read(nom)
    assert len(fichiers) == 3
    return fichiers


def vraies_voix(dossier: Path) -> dict[str, bytes]:
    """Refuse un son sans auteur, sans page ou sans licence admise."""
    liste = (dossier / "liste.tsv").read_bytes()
    lignes = list(csv.DictReader(liste.decode().splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE))
    for ligne in lignes:
        assert LICENCES_ADMISES.fullmatch(ligne["licence"]), ligne
        assert ligne["mot"] and ligne["accent"] and ligne["auteur"] and ligne["page"], ligne
        assert ligne["adresse_licence"] or ligne["licence"] == "Public domain", ligne
    noms = {ligne["fichier"] for ligne in lignes}
    assert all(re.fullmatch(r"[0-9a-f]{12}\.ogg", nom) for nom in noms)
    assert noms == {son.name for son in dossier.glob("*.ogg")}
    sons = {nom: (dossier / nom).read_bytes() for nom in noms}
    return {"LICENCE.txt": LICENCE_VOIX.encode(), "liste.tsv": liste, **sons}


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    zipa, rapidocr, voix, apache = map(Path, sys.argv[1:])
    ecrire("prononciation.zip", prononciation(zipa))
    ecrire("lecture.zip", lecture(rapidocr, apache))
    ecrire("vraies-voix.zip", vraies_voix(voix))
