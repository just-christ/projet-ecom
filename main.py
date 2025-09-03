#!/usr/bin/env python3

import sys
import os
import pandas as pd
from datetime import datetime

# Ajouter le chemin des modules
sys.path.append('src/dags/common')

from transform import clean_orders_from_raw, clean_clients_from_raw, clean_products_from_raw, save_dataframe
from analyze import run_all_analyses


def display_results_summary(results):
    print("\n" + "="*60)
    print("RESUME DES ANALYSES E-COMMERCE")
    print("="*60)
    
    # CA total
    print(f"\nCHIFFRE D'AFFAIRES TOTAL : {results['total_revenue']:.2f} euros")
    
    # CA mensuel
    print("\nCHIFFRE D'AFFAIRES MENSUEL :")
    print(results['monthly_revenue'].to_string(index=False))
    
    # Top 5 produits
    print("\nTOP 5 PRODUITS PAR CA :")
    top_products = results['product_revenue'].head()
    print(top_products[['product_name', 'revenue']].to_string(index=False))
    
    # Nouveaux clients
    print("\nNOUVEAUX CLIENTS PAR DATE :")
    print(results['new_customers_daily'].to_string(index=False))
    
    # Stock actuel (dernière date)
    print("\nSTOCK ACTUEL PAR PRODUIT (dernière date) :")
    latest_stock = results['stock'].groupby('product_id').tail(1)
    stock_summary = latest_stock[['product_name', 'daily_stock']].sort_values('daily_stock')
    print(stock_summary.to_string(index=False))
    
    print("\n" + "="*60)


def display_detailed_results(results):
    print("\n" + "="*60)
    print("RESULTATS DETAILLES")
    print("="*60)
    
    # CA journalier
    print("\nCHIFFRE D'AFFAIRES JOURNALIER (5 derniers jours) :")
    daily_revenue = results['daily_revenue'].tail()
    print(daily_revenue.to_string(index=False))
    
    # Nouveaux clients détaillés
    print("\nNOUVEAUX CLIENTS DETAILLES (5 derniers) :")
    new_customers = results['new_customers_detailed'].tail()
    print(new_customers[['first_date', 'firstname', 'lastname', 'email']].to_string(index=False))
    
    # Stock par produit (dernière date)
    print("\nSTOCK DETAILLE PAR PRODUIT (dernière date) :")
    latest_stock = results['stock'].groupby('product_id').tail(1)
    stock_detailed = latest_stock[['product_name', 'daily_stock', 'cumulative_sales']].sort_values('daily_stock')
    print(stock_detailed.to_string(index=False))
    
    print("\n" + "="*60)


def main():
    print("DEBUT DU PIPELINE E-COMMERCE")
    print("="*40)
    
    start_time = datetime.now()
    
    try:
        # 1. Nettoyage des données
        print("\n1. NETTOYAGE DES DONNEES")
        print("-" * 30)
        
        orders_clean = clean_orders_from_raw()
        clients_clean = clean_clients_from_raw()
        products_clean = clean_products_from_raw()
        
        # 2. Analyses
        print("\n2. ANALYSES")
        print("-" * 30)
        
        results = run_all_analyses()
        
        # 3. Restitution
        print("\n3. RESTITUTION")
        print("-" * 30)
        
        display_results_summary(results)
        display_detailed_results(results)
        
        # 4. Sauvegarde du rapport
        print("\n4. SAUVEGARDE DU RAPPORT")
        print("-" * 30)
        
        # Créer un rapport texte
        report_path = "data/output/rapport_analyse.txt"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write("RAPPORT D'ANALYSE E-COMMERCE\n")
            f.write("="*40 + "\n")
            f.write(f"Date d'analyse : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Chiffre d'affaires total : {results['total_revenue']:.2f} euros\n")
            f.write(f"Nombre de commandes analysées : {len(orders_clean)}\n")
            f.write(f"Nombre de clients analysés : {len(clients_clean)}\n")
            f.write(f"Nombre de nouveaux clients : {len(results['new_customers_detailed'])}\n")
            f.write(f"Nombre de produits : {len(products_clean)}\n")
        
        print(f"Rapport sauvegardé : {report_path}")
        
        # 5. Résumé final
        end_time = datetime.now()
        duration = end_time - start_time
        
        print("\n" + "="*60)
        print("PIPELINE TERMINE AVEC SUCCES")
        print("="*60)
        print(f"Durée d'exécution : {duration.total_seconds():.2f} secondes")
        print(f"Fichiers générés dans : data/output/")
        print("="*60)
        
    except Exception as e:
        print(f"\nERREUR : {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
