# Dictionnaires de Dysco

Des dictionnaires bilingues à télécharger depuis l'application Dysco, pour traduire des mots pris en photo.

| Langues | Fichier |
|---|---|
| Français et espagnol | [fr-es.zip](2024.11.01/fr-es.zip) |
| Français et allemand | [fr-de.zip](2024.11.01/fr-de.zip) |
| Français et italien | [fr-it.zip](2024.11.01/fr-it.zip) |

Chaque archive contient un fichier par sens. Une ligne par mot : `mot|traduction|traduction`, la plus probable d'abord.
Les traductions ne sont pas relues : elles sont à vérifier avant de les apprendre.

**Un fichier publié ne change plus** : l'application vérifie sa taille et sa somme de contrôle. Une nouvelle version va
dans un nouveau dossier.

## Refaire les fichiers

Pour corriger la traduction d'un mot courant, l'ajouter dans `courants`.

1. Télécharger les paquets Debian `dict-freedict-fra-spa`, `spa-fra`, `fra-deu`, `deu-fra` et `fra-ita`
   (version 2024.11.01-2), et les déballer dans `sources` avec `dpkg -x`.
2. `python3 generer.py es=spa de=deu it=ita`

Il n'y a pas de dictionnaire italien-français à la source : ce sens est tiré de l'autre.

## Licences

- Dictionnaires : [CC BY-SA 3.0](LICENCE.txt), d'après FreeDict, WikDict et le Wiktionnaire.
- `generer.py` : [GPL 3](https://www.gnu.org/licenses/gpl-3.0.html).
