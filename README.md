# SchoolManager

Application de bureau de gestion d'un établissement scolaire, écrite en Python avec PyQt6 et SQLite.

## Installation et lancement
```bash
pip install -r requirements.txt
python main.py
```

Au premier lancement, l'application demande la création du compte administrateur. Les données sont stockées dans
`~/.school_manager/`. La variable `SCHOOL_DATA_DIR` permet de choisir un autre emplacement.

Pour générer des données de démonstration dans une base vide :
```bash
python -m scripts.seed_demo
```
Pour remplacer les données de démonstration déjà présentes (en conservant les comptes et le journal) :
```bash
python -m scripts.seed_demo --replace-demo
```

Le générateur crée une classe par niveau (Crèche, Garderie, PS, MS, GS, CP, CE1, CE2,
CM1, CM2, 6è, 5è, 4è et 3è) et 20 élèves par classe par défaut. Le nombre d'élèves
peut être changé avec `--students`, jusqu'à 45 élèves par classe.
Les listes Élèves, Employés et Classes peuvent être filtrées par année scolaire.
Les élèves peuvent être réinscrits à une autre année et les employés affectés à plusieurs années.

Les tests se lancent avec `python -m pytest`.

## Architecture (couches, dépendances vers le bas uniquement)
```
main.py                      point d'entrée, boucle connexion/déconnexion
app/ui/                      PyQt6 : vues génériques (CrudView), formulaires, dialogues  -> services
app/services/                logique métier : permissions, validation, transactions -> repositories
app/repositories/            SQL paramétré uniquement                                      -> database
app/database/                connexion SQLite durcie, migrations versionnées
app/core/                    sécurité (scrypt), RBAC, session, validateurs, exceptions
```
Fonctions : tableau de bord, élèves (import/export CSV, Excel et Calc), enseignants, classes, tarifs scolaires,
encaissements, reçus PDF, annulations, impayés, utilisateurs et sauvegardes.
Les niveaux proposés pour la crèche, la garderie et l'école vont de Crèche, Garderie, PS, MS, GS, CP,
CE1, CE2, CM1, CM2 jusqu'à 6è, 5è, 4è et 3è. Les âges de validation couvrent ces parcours dès un an.
Le générateur de démonstration crée des classes et âges d'élèves cohérents par niveau,
avec des professions fictives pour les tuteurs et les parents.
Les migrations ne remplacent ni ne suppriment les dossiers élèves ou les paiements déjà enregistrés.
La section Salaires sépare les rémunérations de base et l'historique des sorties ; les postes de professeur
peuvent être rémunérés à l'heure, avec calcul automatique selon les heures saisies.
Les tarifs sont associés à une classe et à une année scolaire. Les coordonnées historiques générales des élèves restent dans les bases déjà créées, mais ne sont plus
affichées ni exportées. La fiche élève permet de renseigner les noms et téléphones facultatifs du tuteur,
du père et de la mère, ainsi que leurs professions ; ces informations sont incluses dans l'import/export CSV.
Les tarifs d'écolage sont définis par classe et année scolaire : le droit distingue la nouvelle
inscription de la réinscription ; les autres postes comprennent la photocopie, la tenue, le calendrier,
classe verte, enveloppe, fête de fin d'année, autre et
mensualités de septembre à juin. La situation de chaque élève affiche ces 18 postes séparément.
Le type d'inscription est proposé selon l'historique annuel de l'élève et peut être corrigé à la
saisie ou lors d'une réinscription.
Les dates limites des tarifs sont configurées par classe et année scolaire. L'écolage mensuel utilise
un jour limite unique (par exemple le 10) appliqué à chaque mois de septembre à juin; si ce jour
n'existe pas dans un mois, la date limite est le dernier jour du mois. Les autres frais gardent leur
date limite propre. Les anciennes lignes sans échéance sont signalées dans l'onglet Impayés et doivent
être renseignées dans « Tarifs par classe ». Un frais est impayé à partir du lendemain de sa date limite
si un solde reste dû.
L'onglet Impayés filtre par classe et par frais; choisir un mois d'écolage inclut les frais échus
jusqu'à cette date limite, selon l'ordre scolaire de septembre à juin. Le tableau et l'export partagent
les mêmes filtres; les exports incluent le solde de chaque poste ainsi que le total par élève.
Les imports et exports tabulaires acceptent CSV (UTF-8, BOM à l'export, séparateur détecté à l'import),
XLSX, XLS et ODS. Les imports valident les colonnes et rapportent les erreurs par ligne.
La fiche élève peut contenir le tuteur et les noms du père et de la mère ; ces trois informations sont facultatives.

## Sécurité
- Mots de passe : scrypt + sel aléatoire, comparaison à temps constant, politique de complexité.
- Connexion : verrouillage après 5 échecs (5 min), message identique si l'utilisateur n'existe pas, déconnexion après 15 min d'inactivité, changement de mot de passe forcé pour les comptes créés par un admin.
- Pas de mot de passe par défaut : l'admin est créé au premier lancement.
- Accès par rôle (administrateur / secrétariat / enseignant), vérifié dans les services et dans l'interface.
- SQL : requêtes paramétrées, tri en liste blanche, `LIKE` échappé ; contraintes CHECK/UNIQUE/FOREIGN KEY en base.
  Les valeurs utilisateur ne sont jamais interpolées dans le SQL. Un ORM n'est pas une protection en soi :
  le projet conserve les paramètres SQLite liés et les listes blanches pour éviter une migration de persistance
  risquée sans gain de sécurité démontré.
- Fichiers de données en 0600 / dossiers 0700, `secure_delete`, `trusted_schema=OFF`, export CSV protégé contre l'injection de formules, import limité à 25 Mo.
- Sauvegarde à chaud avec contrôle d'intégrité et rotation.
- Les paiements enregistrés sont conservés ; une erreur se traite par une annulation motivée.
- Limite connue : SQLite standard n'est pas chiffré ; pour chiffrer au repos, utiliser SQLCipher ou le chiffrement du disque (BitLocker/LUKS).

## Performance (30 000+ élèves)
Pagination SQL (100 lignes en mémoire), recherche par préfixe sur index NOCASE, tri côté serveur, WAL, insertions en masse par `executemany` dans une seule transaction.

## Ajouter un module
1. migration dans `schema.py` · 2. repository · 3. service (`CrudService` + `validate`) · 4. fonction dans `ui/views.py` · 5. entrée dans `main_window.py`.
