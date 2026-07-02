# PROJECT CODES

Ce projet propose un système de revente de licences acquises par des codes.

Le système modifie le code de téléchargement, en crée un nouveau qui n'est connu que par l'acheteur qui recevra un nouveau code unique lié à la licence qu'il vient d'acheter.

Le principe s'appelle la rotation de clé au transfert.

## Description

Système de revente de licences par code.

Le projet propose une API backend qui gère :
- l'enregistrement de licences et de codes
- la vérification d'un code de téléchargement
- la rotation du code lors d'un transfert vers un nouvel acheteur
- l'historique de transfert lié à chaque licence
- la mise en liste noire des anciens codes pour détection de fraude
- l'envoi du nouveau code via un canal sécurisé simulé
- la confirmation de réception par l'acheteur dans un délai donné

## Architecture proposée

- `app/main.py` : serveur FastAPI
- `app/schemas.py` : modèles de requête et de réponse
- `app/storage.py` : stockage en mémoire et logique de rotation

## Installation

```bash
python -m pip install -r requirements.txt
```

## Lancement

```bash
uvicorn app.main:app --reload
```

Ouvre ensuite l'interface graphique dans ton navigateur :

- `http://127.0.0.1:8000/`

## Endpoints principaux

- `POST /licenses` : créer une nouvelle licence
- `GET /licenses/{license_id}` : récupérer les informations d'une licence
- `POST /licenses/{license_id}/transfer` : transférer une licence à un nouvel acheteur
- `POST /licenses/{license_id}/confirm-reception` : confirmer la réception du nouveau code par l'acheteur
- `POST /verify-code` : vérifier qu'un code est valide (les anciens codes blacklistés sont signalés comme fraude)
