# Fichiers à télécharger de Dysco

Ce que l'application Dysco télécharge à la demande : des dictionnaires, et des composants trop lourds pour y être inclus.

## Dictionnaires

Ils traduisent des mots pris en photo.

| Langues | Fichier |
|---|---|
| Français et espagnol | [fr-es.zip](2024.11.01/fr-es.zip) |
| Français et allemand | [fr-de.zip](2024.11.01/fr-de.zip) |
| Français et italien | [fr-it.zip](2024.11.01/fr-it.zip) |

Chaque archive contient un fichier par sens. Une ligne par mot : `mot|traduction|traduction`, la plus probable d'abord.
Les traductions ne sont pas relues : elles sont à vérifier avant de les apprendre.

**Un fichier publié ne change plus** : l'application vérifie sa taille et sa somme de contrôle. Une nouvelle version va
dans un nouveau dossier.

## Composants

Dans le dossier [composants/2026-12-25](composants/2026-12-25). Eux non plus ne changent plus.

| Fichier | Contenu | Taille |
|---|---|---|
| `prononciation.zip` | Le modèle ZIPA, qui écrit les sons entendus | 55 Mo |
| `lecture.zip` | Les modèles PP-OCRv6, qui lisent les mots d'une photo | 27 Mo |
| `vraies-voix.zip` | 3 439 mots anglais dits par de vraies personnes | 13 Mo |

`composants.py` les fabrique et vérifie que chaque son a son auteur et sa licence ; son en-tête dit comment le lancer.
Ses sources : la publication `asr-models` de [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx/releases/tag/asr-models),
[RapidOCR 3.10.1](https://pypi.org/project/rapidocr/3.10.1/) et le dossier préparé par `tools/lingua-libre/preparer.py`
de Dysco. Sans les sons d'origine, `vraies-voix.zip`, une fois ouvert, sert de dossier.

## Voix enregistrées d'avance

Dans le dossier [voix](voix), un dossier par date. Elles non plus ne changent plus.

| Fichier | Contenu |
|---|---|
| [`2026-12-29/estelle.zip`](voix/2026-12-29/estelle.zip) | Les consignes de Dysco en français, dites par une voix de synthèse |
| [`2026-12-31/estelle.zip`](voix/2026-12-31/estelle.zip) | La même voix, avec aussi les mots français proposés par Dysco |
| [`2026-12-31-2/estelle.zip`](voix/2026-12-31-2/estelle.zip) | Avec aussi les phrases du plongeur, de l'alpiniste et du coureur |
| [`2027-01-01/estelle.zip`](voix/2027-01-01/estelle.zip) | Avec aussi les phrases ajoutées ou changées depuis |
| `alice.zip`, `juliette.zip`, `manon.zip`, `antoine.zip` et `victor.zip` dans [`2027-01-01`](voix/2027-01-01) | Les consignes de Dysco en français, dites par cinq autres voix de synthèse |
| [`2027-01-02/emily.zip`](voix/2027-01-02/emily.zip) | Les mots anglais proposés par Dysco, dits par une voix de synthèse britannique |

`liste.tsv` dit ce que contient chaque son. Les sons sont fabriqués par intelligence artificielle, avec
`tools/voix-enregistrees` de Dysco ; `voix.py` les range dans l'archive.

## Refaire les dictionnaires

Pour corriger la traduction d'un mot courant, l'ajouter dans `courants`.

1. Télécharger les paquets Debian `dict-freedict-fra-spa`, `spa-fra`, `fra-deu`, `deu-fra` et `fra-ita`
   (version 2024.11.01-2), et les déballer dans `sources` avec `dpkg -x`.
2. `python3 generer.py es=spa de=deu it=ita`

Il n'y a pas de dictionnaire italien-français à la source : ce sens est tiré de l'autre.

## Licences

- Dictionnaires : [CC BY-SA 3.0](LICENCE.txt), d'après FreeDict, WikDict et le Wiktionnaire.
- Composants : ZIPA sous CC BY 4.0, PP-OCRv6 sous Apache 2.0, chaque son sous la licence écrite dans `liste.tsv`. Chaque
  archive contient `LICENCE.txt`.
- Voix enregistrées d'avance : la licence est dans chaque archive. Estelle et Antoine : CC0. Alice, Juliette, Manon et
  Victor : CC BY 4.0, d'après le corpus CML-TTS. Emily : CC BY 4.0,
  d'après le corpus VCTK.
- `generer.py`, `composants.py` et `voix.py` : [GPL 3](https://www.gnu.org/licenses/gpl-3.0.html).
