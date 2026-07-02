# PROJECT CODES

Ce projet propose un système de revente de licences basé sur la rotation de clé au transfert.

Le principe est le suivant : lorsqu’une licence est vendue à un nouvel acheteur, le code de téléchargement courant est remplacé par un nouveau code unique, connu uniquement par le nouvel acheteur. L’ancien code est ensuite mis en liste noire pour éviter toute réutilisation frauduleuse.

## Description

Project Codes implémente une API backend qui gère :
- l’enregistrement de licences et de codes ;
- la vérification d’un code de téléchargement ;
- la rotation du code lors d’un transfert vers un nouvel acheteur ;
- l’historique des transferts lié à chaque licence ;
- la mise en liste noire des anciens codes pour la détection de fraude ;
- l’envoi du nouveau code via un canal sécurisé simulé ;
- la confirmation de réception par l’acheteur dans un délai donné.

## Architecture proposée

- app/main.py : serveur FastAPI et endpoints principaux ;
- app/schemas.py : modèles de requête, de réponse et de données ;
- app/storage.py : stockage en mémoire, index des codes et logique de rotation ;
- app/static/ : interface web simple pour tester le fonctionnement du système.

### Schéma simplifié

```text
Utilisateur
   │
   ▼
Interface web
   │
   ▼
API FastAPI
   │
   ├── Création / lecture d’une licence
   ├── Transfert de licence
   ├── Confirmation de réception
   └── Vérification de code
           │
           ▼
    Stockage mémoire
    ├── licences
    ├── index par code
    └── blacklist
```

## Installation

```bash
python -m pip install -r requirements.txt
```

## Lancement

```bash
uvicorn app.main:app --reload
```

Puis ouvre l’interface graphique dans ton navigateur :

- http://127.0.0.1:8000/

## Endpoints principaux

- POST /licenses : créer une nouvelle licence ;
- GET /licenses/{license_id} : récupérer les informations d’une licence ;
- POST /licenses/{license_id}/transfer : transférer une licence à un nouvel acheteur ;
- POST /licenses/{license_id}/confirm-reception : confirmer la réception du nouveau code par l’acheteur ;
- POST /verify-code : vérifier qu’un code est valide ou blacklisté.

## Fonctionnement détaillé

### 1. Demande de licence
1. Un utilisateur ou un vendeur initialise la création d’une licence.
2. Il fournit un code d’origine et un propriétaire initial.
3. L’API crée une nouvelle licence avec un identifiant unique.
4. Le code d’origine est enregistré comme code courant actif.
5. La licence devient disponible pour un premier usage ou pour une future revente.

### 2. Vérification d’un code
1. Un utilisateur soumet un code à l’API via l’endpoint de vérification.
2. Le système regarde d’abord si ce code est présent dans la blacklist.
3. Si oui, le système considère qu’il peut s’agir d’un ancien code réutilisé et signale une potentielle fraude.
4. Sinon, le système cherche si ce code correspond à une licence active existante.
5. Si le code est reconnu, la licence associée est renvoyée avec un message de validité.
6. Si le code est inconnu, l’API répond que le code est invalide.

### 3. Vente de licence
1. Le vendeur possède la licence actuelle et connaît le code courant associé.
2. Il fournit ce code courant ainsi que l’identité du nouvel acheteur.
3. L’API vérifie que le code fourni correspond bien au code actif de la licence.
4. Si la vérification réussit, un nouveau code unique est généré pour le transfert.
5. L’ancien code est immédiatement ajouté à la blacklist pour empêcher toute réutilisation frauduleuse.
6. Le nouveau code devient le code courant de la licence.
7. Le propriétaire de la licence est remplacé par l’acheteur indiqué.
8. Une entrée de transfert est ajoutée à l’historique de la licence avec les informations du nouvel acheteur et la date du transfert.

### 4. Confirmation de vente / réception
1. L’acheteur reçoit le nouveau code généré pour la licence.
2. Il envoie ce code à l’API avec son identité pour confirmer la réception.
3. Le système cherche un transfert en attente correspondant à ce code.
4. Si le transfert existe et que l’acheteur correspond bien à celui indiqué, la confirmation est acceptée.
5. Si la confirmation se fait avant le délai imparti, l’état du transfert passe à confirmé.
6. Si le délai est dépassé, l’état du transfert devient expiré et la confirmation est refusée.
7. Une fois confirmé, la transaction est considérée comme finalisée côté logique métier.

### 5. Rôle du stockage
1. Le stockage en mémoire conserve les licences actives.
2. Il maintient un index permettant de retrouver une licence à partir d’un code.
3. Il conserve aussi la blacklist des anciens codes pour détecter les tentatives de fraude.
4. Il enregistre l’historique des transferts pour suivre l’évolution d’une licence au fil des ventes.