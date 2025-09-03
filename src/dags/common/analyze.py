import pandas as pd
import os
from datetime import datetime


def compute_daily_stock(orders_df, initial_stock=1000):
    print("Calcul du stock journalier...")
    
    # Grouper par date et produit pour calculer les quantités vendues
    daily_sales = orders_df.groupby(['order_date', 'product_id'])['quantity'].sum().reset_index()
    daily_sales.columns = ['date', 'product_id', 'quantity_sold']
    
    # Créer un DataFrame avec toutes les dates et tous les produits
    all_dates = orders_df['order_date'].unique()
    all_products = orders_df['product_id'].unique()
    
    # Créer toutes les combinaisons date/produit
    date_product_combinations = []
    for date in all_dates:
        for product in all_products:
            date_product_combinations.append({'date': date, 'product_id': product})
    
    full_df = pd.DataFrame(date_product_combinations)
    
    # Fusionner avec les ventes
    stock_df = full_df.merge(daily_sales, on=['date', 'product_id'], how='left')
    stock_df['quantity_sold'] = stock_df['quantity_sold'].fillna(0)
    
    # Calculer le stock cumulé par produit
    stock_df = stock_df.sort_values(['product_id', 'date'])
    stock_df['cumulative_sales'] = stock_df.groupby('product_id')['quantity_sold'].cumsum()
    stock_df['daily_stock'] = initial_stock - stock_df['cumulative_sales']
    
    # Ajouter les noms des produits
    product_names = orders_df[['product_id', 'product_name']].drop_duplicates()
    stock_df = stock_df.merge(product_names, on='product_id', how='left')
    
    print(f"Stock journalier calculé pour {len(stock_df)} enregistrements")
    return stock_df


def track_new_customers(clients_df, orders_df):
    print("Suivi des nouveaux clients...")
    
    # Identifier les nouveaux clients par date
    clients_df_sorted = clients_df.sort_values(['customer_id', 'date'])
    
    # Pour chaque client, trouver sa première apparition
    first_appearance = clients_df_sorted.groupby('customer_id')['date'].min().reset_index()
    first_appearance.columns = ['customer_id', 'first_date']
    
    # Compter les nouveaux clients par date
    new_customers_daily = first_appearance.groupby('first_date').size().reset_index()
    new_customers_daily.columns = ['date', 'new_customers_count']
    
    # Ajouter les informations des clients
    new_customers_detailed = first_appearance.merge(
        clients_df[['customer_id', 'firstname', 'lastname', 'email']].drop_duplicates(),
        on='customer_id'
    )
    
    # Calculer le total cumulé de nouveaux clients
    new_customers_daily = new_customers_daily.sort_values('date')
    new_customers_daily['cumulative_new_customers'] = new_customers_daily['new_customers_count'].cumsum()
    
    print(f"Suivi des nouveaux clients terminé : {len(new_customers_daily)} dates")
    return new_customers_daily, new_customers_detailed


def compute_monthly_revenue(orders_df):
    print("Calcul du chiffre d'affaires...")
    
    # Calculer le CA par commande
    orders_df['revenue'] = orders_df['quantity'] * orders_df['price']
    
    # CA total
    total_revenue = orders_df['revenue'].sum()
    print(f"CA total : {total_revenue:.2f} euros")
    
    # CA mensuel
    monthly_revenue = orders_df.groupby(orders_df['order_date'].dt.to_period('M'))['revenue'].sum().reset_index()
    monthly_revenue.columns = ['month', 'monthly_revenue']
    monthly_revenue['month'] = monthly_revenue['month'].astype(str)
    
    # CA journalier
    daily_revenue = orders_df.groupby('order_date')['revenue'].sum().reset_index()
    daily_revenue.columns = ['date', 'daily_revenue']
    
    # CA par produit
    product_revenue = orders_df.groupby(['product_id', 'product_name'])['revenue'].sum().reset_index()
    product_revenue = product_revenue.sort_values('revenue', ascending=False)
    
    print(f"CA mensuel calculé pour {len(monthly_revenue)} mois")
    return monthly_revenue, daily_revenue, product_revenue, total_revenue


def run_all_analyses(orders_path="data/processed/orders_clean.csv", 
                    clients_path="data/processed/clients_clean.csv",
                    output_dir="data/output"):
    print("Début des analyses complètes...")
    
    # Charger les données nettoyées
    orders_df = pd.read_csv(orders_path)
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    
    clients_df = pd.read_csv(clients_path)
    clients_df['date'] = pd.to_datetime(clients_df['date'])
    
    # Créer le dossier de sortie
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Stock journalier
    stock_df = compute_daily_stock(orders_df)
    stock_df.to_csv(f"{output_dir}/daily_stock.csv", index=False)
    print(f"Stock journalier sauvegardé : {output_dir}/daily_stock.csv")
    
    # 2. Nouveaux clients
    new_customers_daily, new_customers_detailed = track_new_customers(clients_df, orders_df)
    new_customers_daily.to_csv(f"{output_dir}/new_customers_daily.csv", index=False)
    new_customers_detailed.to_csv(f"{output_dir}/new_customers_detailed.csv", index=False)
    print(f"Suivi nouveaux clients sauvegardé : {output_dir}/new_customers_*.csv")
    
    # 3. Chiffre d'affaires
    monthly_revenue, daily_revenue, product_revenue, total_revenue = compute_monthly_revenue(orders_df)
    monthly_revenue.to_csv(f"{output_dir}/monthly_revenue.csv", index=False)
    daily_revenue.to_csv(f"{output_dir}/daily_revenue.csv", index=False)
    product_revenue.to_csv(f"{output_dir}/product_revenue.csv", index=False)
    print(f"Analyses CA sauvegardées : {output_dir}/*_revenue.csv")
    
    # Sauvegarder le CA total dans un fichier texte
    with open(f"{output_dir}/total_revenue.txt", "w") as f:
        f.write(f"Chiffre d'affaires total : {total_revenue:.2f} euros\n")
    
    print("Toutes les analyses terminées et sauvegardées")
    
    return {
        'stock': stock_df,
        'new_customers_daily': new_customers_daily,
        'new_customers_detailed': new_customers_detailed,
        'monthly_revenue': monthly_revenue,
        'daily_revenue': daily_revenue,
        'product_revenue': product_revenue,
        'total_revenue': total_revenue
    }


if __name__ == "__main__":
    # Test des analyses
    results = run_all_analyses()
