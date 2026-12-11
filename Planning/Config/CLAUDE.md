# CLAUDE.md — Planning WILBOW

Règles permanentes de génération du planning hebdomadaire de Wilbow SA
(fibre optique / télécom). Interlocuteur : **Geoffrey Therasse**, manager.

## À lire avant toute action

1. `_notes_planning.md` — **en entier**. C'est le mémo qui trace toutes les
   décisions, absences, échanges de chantiers et règles prises au fil des
   semaines. Il fait autorité sur l'historique.
2. Le script `gen_planning_s<sem>.py` du numéro de semaine le plus élevé
   présent, pour la structure exacte du dict `PLANNING`.

## Objectif

Produire chaque semaine **deux PDF A4 paysage, 1 page**, à partir d'une
**seule source de données** (le dict `PLANNING`) :

1. **Planning chantier** — qui fait quoi, où, quel JMS — pour l'équipe terrain.
2. **Check in @ Work** — pour le secrétariat, avec **uniquement** les codes
   C@W (aucun détail chantier), généré par le même script en mode `caw`, afin
   que les deux documents ne puissent jamais diverger.

## Règles strictes de contenu

- **Seuls les dossiers confirmés apparaissent.** Rien de « à planifier » n'est
  affiché — case grisée à la place.
- 1 colonne = 1 jour. Les noms d'équipe / de jointeur sont rappelés dans
  **chaque** colonne, au-dessus de leur JMS.
- **Absences** affichées avec leur motif exact — `CONGÉ`, `MALADIE`,
  `FORMATION`, `RÉCUP`, `ABSENT`, `EN ATTENTE` — via les pastilles de couleur
  déjà définies dans `ABS_STYLE`.
- **Notes** :
  - `commun` (pastille bleue) — plusieurs personnes ou équipes partagent un
    même chantier **confirmé** (ex. « + P. Mattiuz », « + Équipe 2 ») ;
  - `alt` (grise, pointillés) — tags informationnels (ex. « PW ») ;
  - `prov` (orange, pointillés) — associations **non confirmées**.
- Numéros JMS **cliquables** vers Monday.com. Chercher le numéro à la fois
  dans le **nom** de l'item et dans sa colonne **Référence**
  (`text_mkyv4qd0`).
- **Horodatage automatique** (date + heure, Europe/Brussels) régénéré à chaque
  génération de PDF.

## Ne jamais deviner — demander

- **Chaque fois qu'un JMS ou un chantier est attribué sans code Check-in @ Work
  (C@W) précisé : demander le code avant de générer les PDF.** Ne jamais
  deviner, ne jamais laisser une case C@W vide silencieusement.
- Plus généralement : **toute instruction ambiguë** (quelle semaine ? quel jour
  exact ? qui remplace qui ?) fait l'objet d'une question **avant** d'agir,
  jamais d'une supposition.

## Monday.com

Board « Chantiers » : **`5089236279`**.

Toute modification de planning se répercute **en parallèle** sur Monday.com —
date prévue et personnes assignées :

| Travail | Colonne date | Colonne personnes |
| --- | --- | --- |
| Soufflage | `date_mkyvzxy9` | `multiple_person_mkyvbk74` |
| Jointage | `date_mkyvm1ch` | `multiple_person_mkyvz89e` |

> **Exception absolue : les chantiers BTO ne sont JAMAIS modifiés sur
> Monday.com.**

### Statut chantier — passage en « Planifié »

**Règle du 09/11/2026.** Dès qu'un dossier reçoit une date dans le planning,
son **statut chantier** (`color_mkyvga45`) passe à **`Planifié`**. Une
automatisation du board le déplace alors dans le répertoire « Planifié ».
Cela fait partie de la mise à jour parallèle, au même titre que la date et
les personnes — jamais une étape séparée à réclamer.

**Ne jamais rétrograder un dossier déjà plus avancé.** Le passage en
`Planifié` ne vaut que depuis un statut d'avant-planification :
`À analyser`, `A Visiter`, `A préparer`, `À Planifier Soufflage`,
`A Planifier Jointage`. Un dossier en `En cours Soufflage`,
`En Cours Jointage`, `A Encoder`, `À Facturer` ou `Dossier Terminé` **n'est
pas touché** : il a dépassé le stade de la planification.

**Confirmé le 11/12/2026 — ne plus poser la question.** Geoffrey a validé
explicitement le passage en `Planifié` des dossiers venant du groupe
« Nouveau Dispatch » au statut `À analyser`, ainsi que de ceux en `A Visiter`
et `A préparer` : « oui continue à les passer en Planifié ». Ce point **ne se
redemande plus** à chaque dossier — il s'applique d'office, dans les limites
du paragraphe précédent (jamais de rétrogradation) et de l'exception BTO
ci-dessous.

**Les chantiers BTO ne bougent jamais.** Règle rappelée par Geoffrey le 14/11/2026 :
un chantier BTO **reste dans le groupe BTO** et **n'est JAMAIS passé en `Planifié`**,
même lorsqu'il reçoit une date dans le planning. La règle du passage en `Planifié`
ci-dessus ne s'y applique pas, pas plus que la date et les personnes — rien n'est
modifié sur un chantier BTO, c'est l'exception absolue.

**C'est le code C@W qui tranche, pas le groupe du board.** Un item peut se trouver dans
le groupe BTO sans être un chantier BTO. Règle donnée par Geoffrey le 14/11/2026 :

| Code C@W de la prestation | Traitement |
| --- | --- |
| `BTO` | Chantier BTO : **rien n'est modifié**, il reste dans le groupe BTO. |
| **Autre** (PANDA+, FIFTHNET…) | Chantier normal : date, personnes et passage en `Planifié` comme d'habitude, **même si l'item est classé dans le groupe BTO**. |

En cas de doute sur la nature d'un dossier, demander — l'exception joue dans les deux
sens, et un chantier normal laissé en BTO est une perte d'information autant qu'un BTO
déplacé à tort.

Lors d'un ajout de personnes, **relire la valeur brute** de la colonne et
reconstruire la liste complète : une écriture partielle écrase les personnes
déjà assignées. Vérifier ensuite l'état réel sur le board, pas seulement le
retour de la mutation.

## Livrables

**Un seul fichier PDF par semaine, deux pages** (règle du 13/09/2026) :

| Page | Contenu | Destinataire |
| --- | --- | --- |
| 1 | Planning chantier — qui fait quoi, où, quel JMS | Équipe terrain |
| 2 | Check in @ Work — uniquement les codes C@W | Secrétariat |

Les deux pages sont générées à partir du **même** dict `PLANNING`, elles ne peuvent donc
pas diverger. Chaque page conserve sa propre hauteur de ligne optimale.

- Nom du fichier : `Planning WILBOW - S<sem> - <jours> <mois> <année>.pdf`
- Emplacement : **`Grille Planning/`** — tout y va, le dossier `Check-in @ Work/` n'est plus
  alimenté.
- **Un seul fichier par semaine.** Pas de copie en double, pas de PDF C@W séparé.
- Le script prend le chemin de sortie en unique argument :
  `python3 _modele_planning_s<sem>.py "Grille Planning/Planning WILBOW - S<sem> - ....pdf"`
- **Vérification visuelle obligatoire avant livraison** : convertir **les deux pages** en
  image et les regarder. Le script refuse déjà de produire autre chose que 2 pages, mais il
  ne juge pas la mise en page. Si une page déborde, ajuster (marges, taille de police)
  **sans jamais couper de contenu**.

## Livraison des documents — toujours donner la commande

Les PDF sont générés et commités dans ce dépôt, mais **Claude Code n'a aucun accès au
disque de Geoffrey** (session distante) : il ne peut donc pas déposer lui-même les fichiers.
**Terminer systématiquement chaque livraison par la commande à exécuter**, sans attendre
qu'elle soit demandée :

```powershell
cd "C:\Users\123\Desktop\WILBOW\Claude\Planning"
git pull
```

Elle dépose les PDF directement dans `Grille Planning\` et met à jour le script de la
semaine et le mémo au passage. Les fichiers de même nom sont écrasés : c'est voulu — un
seul fichier par document et par semaine.

Préciser à chaque fois **quels fichiers** la commande met à jour.

Le double-clic sur `maj.bat`, à la racine du dossier, fait exactement la même chose sans
ouvrir de terminal.

**Historique** : une tâche planifiée Windows (« Planning WILBOW - maj ») a fait ce
`git pull` automatiquement toutes les 10 minutes **du 28/09 au 01/10/2026**. Geoffrey l'a
**supprimée le 01/10** ; la récupération est donc redevenue manuelle. Ne pas la remettre en
place sans sa demande explicite.

### Trois façons de récupérer les documents

Claude Code tourne dans un conteneur distant : **il n'a aucun accès au disque de Geoffrey**
et ne peut donc pas exécuter lui-même la mise à jour. Trois solutions, de la plus manuelle
à la plus automatique :

1. **La commande à la main** (ci-dessus) — c'est le mode de secours, toujours valable.
2. **`maj.bat`**, à la racine du dossier : un double-clic fait le `git pull` et affiche une
   erreur lisible s'il échoue. Rien à retenir, rien à taper.
3. **Tâche planifiée Windows** (essayée puis abandonnée, voir l'historique ci-dessus) :
   `maj.bat auto` exécuté automatiquement toutes les 10 minutes. Les PDF se mettent à jour seuls, plus aucune action. À installer une fois,
   dans un PowerShell **ordinaire** (pas besoin d'administrateur — la tâche est enregistrée
   pour l'utilisateur courant) :

   ```powershell
   $dossier = "C:\Users\123\Desktop\WILBOW\Claude\Planning"
   $action  = New-ScheduledTaskAction -Execute "$dossier\maj.bat" -Argument "auto" -WorkingDirectory $dossier
   $decl    = New-ScheduledTaskTrigger -Once -At (Get-Date) `
                -RepetitionInterval (New-TimeSpan -Minutes 10)
   Register-ScheduledTask -TaskName "Planning WILBOW - maj" -Action $action `
                -Trigger $decl -Description "git pull des plannings WILBOW" -Force
   ```

   Pour la retirer : `Unregister-ScheduledTask -TaskName "Planning WILBOW - maj" -Confirm:$false`.

   ⚠️ `schtasks /create /tr "\"...\""` **ne fonctionne pas en PowerShell** : `\"` n'y est
   pas un échappement valide et la commande est rejetée (« Argument ou option non valide »).
   Les applets `New-ScheduledTaskAction` / `Register-ScheduledTask` ci-dessus évitent ce
   piège de guillemets.

   Le paramètre `auto` supprime les `pause` et les temporisations du script : sans lui, une
   tâche planifiée qui échoue resterait bloquée indéfiniment sur une fenêtre invisible.
   Une brève fenêtre de console apparaît à chaque exécution ; c'est le comportement normal
   d'un `.bat` planifié.

   ⚠️ **La tâche doit être supprimée depuis le même niveau de droits que celui qui l'a
   créée.** Créée dans un PowerShell administrateur, elle refuse `Unregister-ScheduledTask`
   depuis un PowerShell ordinaire (« Accès refusé », HRESULT 0x80070005).

**Solution retenue aujourd'hui : la 1 ou la 2** — la tâche planifiée a été supprimée le
01/10/2026. Donner la commande à chaque livraison.

## Après chaque modification

- Mettre à jour le gabarit `_modele_planning_s<sem>.py` (copie du script de la
  semaine).
- Ajouter au mémo `_notes_planning.md` une entrée décrivant le changement.
- Committer : le dépôt doit refléter l'état réel, sans rattrapage a posteriori.

## Rythme de travail

On ne maintient activement **qu'une semaine à la fois** en général. Préparer
les semaines suivantes à l'avance quand des instructions datées dans le futur
sont données est un **pattern accepté et courant** : plusieurs semaines peuvent
être « actives » en parallèle.
