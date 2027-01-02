"""Range dans une archive les sons d'une voix enregistrée d'avance, faits par tools/voix-enregistrees de Dysco.

    python3 voix.py estelle dossier-des-sons [autres-dossiers…]

L'archive est écrite dans « voix », à la date du jour, avec un numéro si cette date a déjà la sienne : un fichier publié ne
change plus. Plusieurs dossiers se complètent ; pour une même phrase, le dernier l'emporte. Une archive publiée, une fois
ouverte, sert de dossier. Le programme affiche sa taille et sa somme SHA-256, à recopier dans
PaquetsDeVoix.kt. Les mêmes sons donnent le même fichier.
"""

import datetime
import hashlib
import itertools
import re
import sys
import zipfile
from pathlib import Path

MODELE = """Voix de synthèse : ces sons sont fabriqués par intelligence artificielle, personne ne les a prononcés.
Modèle : Qwen3-TTS 0.6B Base (Alibaba, équipe Qwen), licence Apache 2.0.
"""


def cml_tts(lecteur: int) -> str:
    return f"""{MODELE}Timbre d'après un enregistrement du lecteur {lecteur} de CML-TTS (lectures LibriVox), licence CC BY 4.0, raccourci et converti.
Source : https://www.openslr.org/146/ et https://huggingface.co/kyutai/tts-voices
Sons : CC BY 4.0, https://creativecommons.org/licenses/by/4.0/deed.fr
"""


LICENCES = {
    "alice": cml_tts(3267),
    "juliette": cml_tts(7591),
    "manon": cml_tts(10087),
    "victor": cml_tts(2223),
    "emily": f"""{MODELE}Timbre d'après un enregistrement du locuteur p228 du CSTR VCTK Corpus (Yamagishi, Veaux et MacDonald,
université d'Édimbourg), licence CC BY 4.0, raccourci et converti.
Source : https://datashare.ed.ac.uk/handle/10283/3443
Sons : CC BY 4.0, https://creativecommons.org/licenses/by/4.0/deed.fr
""",
    "antoine": f"""{MODELE}Timbre d'après un enregistrement du projet Unmute de Kyutai (kyutai/tts-voices), domaine public (CC0).
Sons : domaine public (CC0), https://creativecommons.org/publicdomain/zero/1.0/deed.fr
""",
    "estelle": """Voix de synthèse : ces sons sont fabriqués par intelligence artificielle, personne ne les a prononcés.
Modèle : Qwen3-TTS 0.6B Base (Alibaba, équipe Qwen), licence Apache 2.0.
Timbre d'après un enregistrement du projet Unmute de Kyutai (kyutai/tts-voices), domaine public (CC0).
Sons : domaine public (CC0), https://creativecommons.org/publicdomain/zero/1.0/deed.fr
""",
}


def sortie_libre(voix: str) -> Path:
    jour = datetime.date.today().isoformat()
    for numero in itertools.count(1):
        sortie = Path(__file__).resolve().parent / "voix" / (jour if numero == 1 else f"{jour}-{numero}") / f"{voix}.zip"
        if not sortie.exists():
            return sortie


def main() -> None:
    voix, dossiers = sys.argv[1], [Path(d) for d in sys.argv[2:]]
    lignes, sons = {}, {}
    for dossier in dossiers:
        entete, *liste = (dossier / "liste.tsv").read_text(encoding="utf-8").splitlines()
        for ligne in liste:
            texte, _, nom = ligne.split("\t")
            if not re.fullmatch(r"[0-9a-f]{12}\.ogg", nom):
                sys.exit("Nom de fichier inattendu dans liste.tsv")
            lignes[texte] = ligne
            sons[nom] = (dossier / nom).read_bytes()
    noms = sorted({ligne.split("\t")[2] for ligne in lignes.values()})
    contenu = {"LICENCE.txt": LICENCES[voix].encode(), "liste.tsv": "\n".join([entete, *lignes.values(), ""]).encode()}
    contenu |= {nom: sons[nom] for nom in noms}
    sortie = sortie_libre(voix)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(sortie, "w") as archive:
        for nom, octets in contenu.items():
            # Une date fixe : la somme ne dépend que du contenu.
            info = zipfile.ZipInfo(nom, (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_STORED if nom.endswith(".ogg") else zipfile.ZIP_DEFLATED
            archive.writestr(info, octets)
    octets = sortie.read_bytes()
    print(f"{sortie.parent.name}/{sortie.name} : {len(noms)} sons, {len(octets)} octets, {hashlib.sha256(octets).hexdigest()}")


if __name__ == "__main__":
    main()
