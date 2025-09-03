import pandas as pd
import sqlite3
import os
from datetime import datetime


def save_dataframe(df, path):
    # Créer le dossier parent s'il n'existe pas
    os.makedirs(os.path.dirname(path), exist_ok=True)
    
    # Sauvegarder le DataFrame
    df.to_csv(path, index=False)
    print(f"DataFrame sauvegardé dans : {path}")


def clean_orders_from_raw(raw_data_dir="data/raw_data/orders/2024/05", output_path="data/processed/orders_clean.csv"):
    print("Début du nettoyage des commandes depuis raw_data...")
    
    import glob
    
    # Lire tous les fichiers CSV du dossier raw_data
    csv_files = glob.glob(f"{raw_data_dir}/orders_*.csv")
    print(f"Fichiers commandes trouvés : {len(csv_files)}")
    
    if not csv_files:
        print(f"Aucun fichier CSV trouvé dans {raw_data_dir}")
        return pd.DataFrame()
    
    # Fusionner tous les DataFrames
    dataframes = []
    for file in csv_files:
        df = pd.read_csv(file)
        dataframes.append(df)
        print(f"Fichier lu : {file} ({len(df)} lignes)")
    
    # Concaténer tous les DataFrames
    df = pd.concat(dataframes, ignore_index=True)
    print(f"Total commandes fusionnées : {len(df)}")
    
    # Conversion des colonnes en minuscules
    df.columns = df.columns.str.lower()
    print("Colonnes converties en minuscules")
    
    # Conversion des types de données
    df['order_date'] = pd.to_datetime(df['order_date'])
    df['quantity'] = df['quantity'].astype('int64')
    df['price'] = df['price'].astype('float64')
    df['order_id'] = df['order_id'].astype('int64')
    df['customer_id'] = df['customer_id'].astype('int64')
    df['product_id'] = df['product_id'].astype('int64')
    print("Types de données convertis")
    
    # Vérification de l'unicité des order_id
    initial_count = len(df)
    df = df.drop_duplicates(subset=['order_id'], keep='first')
    final_count = len(df)
    
    if initial_count != final_count:
        print(f"Doublons supprimés : {initial_count - final_count} commandes")
    else:
        print("Aucun doublon trouvé")
    
    # Vérification des valeurs manquantes
    missing_values = df.isnull().sum()
    if missing_values.any():
        print("Valeurs manquantes détectées :")
        print(missing_values[missing_values > 0])
    else:
        print("Aucune valeur manquante")
    
    # Sauvegarde
    save_dataframe(df, output_path)
    
    print(f"Nettoyage terminé : {len(df)} commandes nettoyées")
    return df


def clean_clients_from_raw(raw_data_dir="data/raw_data/clients/2024/05", output_path="data/processed/clients_clean.csv"):
    print("Début du nettoyage des clients...")
    
    import glob
    
    # Lire tous les fichiers CSV du dossier
    csv_files = glob.glob(f"{raw_data_dir}/clients_*.csv")
    print(f"Fichiers trouvés : {len(csv_files)}")
    
    if not csv_files:
        print(f"Aucun fichier CSV trouvé dans {raw_data_dir}")
        return pd.DataFrame()
    
    # Fusionner tous les DataFrames
    dataframes = []
    for file in csv_files:
        df = pd.read_csv(file)
        dataframes.append(df)
        print(f"Fichier lu : {file} ({len(df)} lignes)")
    
    # Concaténer tous les DataFrames
    df_combined = pd.concat(dataframes, ignore_index=True)
    print(f"Total lignes fusionnées : {len(df_combined)}")
    
    # Conversion des colonnes en minuscules
    df_combined.columns = df_combined.columns.str.lower()
    print("Colonnes converties en minuscules")
    
    # Conversion des types de données
    df_combined['date'] = pd.to_datetime(df_combined['date'])
    df_combined['customer_id'] = df_combined['customer_id'].astype('int64')
    print("Types de données convertis")
    
    # Suppression des doublons (même client, même date)
    initial_count = len(df_combined)
    df_combined = df_combined.drop_duplicates(subset=['date', 'customer_id'], keep='first')
    final_count = len(df_combined)
    
    if initial_count != final_count:
        print(f"Doublons supprimés : {initial_count - final_count} enregistrements")
    else:
        print("Aucun doublon trouvé")
    
    # Vérification des valeurs manquantes
    missing_values = df_combined.isnull().sum()
    if missing_values.any():
        print("Valeurs manquantes détectées :")
        print(missing_values[missing_values > 0])
    else:
        print("Aucune valeur manquante")
    
    # Tri par date et customer_id
    df_combined = df_combined.sort_values(['date', 'customer_id'])
    
    # Sauvegarde
    save_dataframe(df_combined, output_path)
    
    print(f"Nettoyage terminé : {len(df_combined)} enregistrements clients nettoyés")
    return df_combined


def clean_products_from_raw(raw_data_dir="data/raw_data/products/2024/05", output_path="data/processed/products_clean.csv"):
    print("Début du nettoyage des produits...")
    
    import glob
    
    # Lire le fichier principal des produits
    products_file = f"{raw_data_dir}/products.csv"
    if not os.path.exists(products_file):
        print(f"Fichier produits non trouvé : {products_file}")
        return pd.DataFrame()
    
    df_products = pd.read_csv(products_file)
    print(f"Produits chargés : {len(df_products)}")
    
    # Conversion des colonnes en minuscules
    df_products.columns = df_products.columns.str.lower()
    print("Colonnes converties en minuscules")
    
    # Conversion des types de données
    df_products['product_id'] = df_products['product_id'].astype('int64')
    df_products['price'] = df_products['price'].astype('float64')
    df_products['stock_initial'] = df_products['stock_initial'].astype('int64')
    print("Types de données convertis")
    
    # Vérification des valeurs manquantes
    missing_values = df_products.isnull().sum()
    if missing_values.any():
        print("Valeurs manquantes détectées :")
        print(missing_values[missing_values > 0])
    else:
        print("Aucune valeur manquante")
    
    # Sauvegarde
    save_dataframe(df_products, output_path)
    
    print(f"Nettoyage terminé : {len(df_products)} produits nettoyés")
    return df_products


if __name__ == "__main__":
    # Test des fonctions
    clean_orders_from_raw()
    clean_clients_from_raw()
    clean_products_from_raw()
