"""Range dans une archive les sons d'une voix enregistrée d'avance, faits par tools/voix-enregistrees de Dysco.

    python3 voix.py estelle dossier-des-sons

L'archive est écrite dans « voix », à la date du jour. Le programme affiche sa taille et sa somme SHA-256, à recopier dans
PaquetsDeVoix.kt. Les mêmes sons donnent le même fichier.
"""

import datetime
import hashlib
import re
import sys
import zipfile
from pathlib import Path

LICENCES = {
    "estelle": """Voix de synthèse : ces sons sont fabriqués par intelligence artificielle, personne ne les a prononcés.
Modèle : Qwen3-TTS 0.6B Base (Alibaba, équipe Qwen), licence Apache 2.0.
Timbre d'après un enregistrement du projet Unmute de Kyutai (kyutai/tts-voices), domaine public (CC0).
Sons : domaine public (CC0), https://creativecommons.org/publicdomain/zero/1.0/deed.fr
""",
}


def main() -> None:
    voix, dossier = sys.argv[1], Path(sys.argv[2])
    liste = (dossier / "liste.tsv").read_text(encoding="utf-8")
    noms = sorted({ligne.split("\t")[2] for ligne in liste.splitlines()[1:]})
    if not all(re.fullmatch(r"[0-9a-f]{12}\.ogg", nom) for nom in noms):
        sys.exit("Nom de fichier inattendu dans liste.tsv")
    contenu = {"LICENCE.txt": LICENCES[voix].encode(), "liste.tsv": liste.encode()}
    contenu |= {nom: (dossier / nom).read_bytes() for nom in noms}
    sortie = Path(__file__).resolve().parent / "voix" / datetime.date.today().isoformat() / f"{voix}.zip"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(sortie, "w") as archive:
        for nom, octets in contenu.items():
            # Une date fixe : la somme ne dépend que du contenu.
            info = zipfile.ZipInfo(nom, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_STORED if nom.endswith(".ogg") else zipfile.ZIP_DEFLATED
            archive.writestr(info, octets)
    octets = sortie.read_bytes()
    print(f"{sortie.name} : {len(noms)} sons, {len(octets)} octets, {hashlib.sha256(octets).hexdigest()}")


if __name__ == "__main__":
    main()
