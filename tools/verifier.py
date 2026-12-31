"""Vérifie les archives du dépôt : lisibles, sans chemin, avec leur licence, et complètes par rapport à leur liste.

Lancé par tools/check.sh. Aucune dépendance.
"""

import re
import sys
import zipfile
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
TAILLE_MAXIMALE = 100_000_000
SON = re.compile(r"[0-9a-f]{12}\.ogg")


def erreurs(chemin: Path) -> list[str]:
    trouvees = []
    if chemin.stat().st_size >= TAILLE_MAXIMALE:
        trouvees.append("dépasse les 100 Mo permis par GitHub")
    with zipfile.ZipFile(chemin) as archive:
        abime = archive.testzip()
        if abime:
            return [*trouvees, f"fichier abîmé : {abime}"]
        noms = archive.namelist()
        trouvees += [f"nom inattendu : {n}" for n in noms if "/" in n or "\\" in n or n.startswith(".")]
        if chemin.parent.parent.name in ("composants", "voix") and "LICENCE.txt" not in noms:
            trouvees.append("LICENCE.txt manque")
        if "liste.tsv" in noms:
            lignes = archive.read("liste.tsv").decode("utf-8").splitlines()[1:]
            voulus = {ligne.split("\t")[2] for ligne in lignes if ligne.strip()}
            presents = {n for n in noms if SON.fullmatch(n)}
            trouvees += [f"son absent : {n}" for n in sorted(voulus - presents)]
            trouvees += [f"son hors de la liste : {n}" for n in sorted(presents - voulus)]
    return trouvees


def main() -> None:
    archives = sorted(RACINE.rglob("*.zip"))
    mauvaises = 0
    for chemin in archives:
        trouvees = erreurs(chemin)
        mauvaises += bool(trouvees)
        print(f"{'ÉCHEC' if trouvees else 'ok'} {chemin.relative_to(RACINE)}")
        for erreur in trouvees[:10]:
            print(f"   {erreur}")
    print(f"{len(archives)} archives, {mauvaises} en échec")
    sys.exit(1 if mauvaises or not archives else 0)


if __name__ == "__main__":
    main()
