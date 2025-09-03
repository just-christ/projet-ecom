# Pipeline E-commerce Analytics

Ma pipeline Python pour l'analyse de données e-commerce avec extraction Google Drive et analyses pandas.

## Installation Rapide 

## Ce README est généré par une extension vscode

### 1. Cloner le projet


### 2. Créer l'environnement virtuel
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows
```

### 3. Installer les dépendances
```bash
pip install pandas google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### 4. Configuration Google Cloud

#### Créer un projet GCP :
1. Aller sur [Google Cloud Console](https://console.cloud.google.com/)
2. Créer un nouveau projet
3. Activer l'API Google Drive

#### Créer un Service Account :
1. IAM & Admin > Service Accounts
2. Créer un compte de service
3. Télécharger la clé JSON
4. Renommer le fichier en `DE-Projet.json` (ou modifier la variable dans le code)

#### Partager les dossiers Google Drive :
Partager les dossiers `clients/`, `products/`, `orders/` avec l'email du Service Account.

### 5. Variables à modifier (optionnel)

Dans `src/dags/common/extract.py` :
```python
SERVICE_ACCOUNT_FILE = "votre-fichier.json"  # Ligne 15
```

## Structure du Projet

```
ecommerce-analytics/
├── data/
│   ├── raw_data/          # Données brutes extraites
│   ├── processed/         # Données nettoyées
│   └── output/           # Résultats d'analyses
├── src/dags/common/
│   ├── extract.py        # Extraction Google Drive
│   ├── transform.py      # Nettoyage des données
│   └── analyze.py        # Analyses pandas
├── main.py               # Pipeline principal
└── DE-Projet.json        # Clés Service Account
```

## Utilisation

### Pipeline complet :
```bash
python3 main.py
```

### Étapes individuelles :
```python
# Nettoyage des données
from src.dags.common.transform import clean_orders_from_raw, clean_clients_from_raw
clean_orders_from_raw()
clean_clients_from_raw()

# Analyses
from src.dags.common.analyze import run_all_analyses
results = run_all_analyses()
```

## Fonctionnalités

- **Extraction Google Drive** : Récupération automatique des fichiers
- **Nettoyage des données** : Typage, dédoublonnage, validation
- **Analyses** :
  - Stock journalier par produit
  - Suivi des nouveaux clients
  - Chiffre d'affaires mensuel
- **Export** : Résultats en CSV et affichage console

## Configuration

### Variables d'environnement (optionnel) :
```bash
export GOOGLE_APPLICATION_CREDENTIALS="chemin/vers/votre-fichier.json"
```

### Personnalisation des chemins :
Modifier les variables dans les fonctions :
- `raw_data_dir` : Dossier des données brutes
- `output_path` : Chemin de sortie
- `output_dir` : Dossier des résultats

## Exemple de Sortie

```
CHIFFRE D'AFFAIRES TOTAL : 55812.11 euros

TOP 5 PRODUITS PAR CA :
product_name  revenue
  Product_18  5019.70
   Product_5  4663.29
  Product_14  4456.10

NOUVEAUX CLIENTS PAR DATE :
      date  new_customers_count
2024-05-01                   16
2024-05-02                    6
```

## Développement

### Tests :
```bash
# Test des fonctions individuelles
python3 -c "from src.dags.common.transform import clean_orders_from_raw; clean_orders_from_raw()"
```
