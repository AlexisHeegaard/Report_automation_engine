#this script handles the generation of synthetic clients profiles
# the construction of their portfolios based on their risk profiles
# and the retrieval of historical market data for the asset in their portfolio


import pandas as pd
import numpy as np
import sqlite3
import yfinance as yf
import os
import random
from  faker import Faker
from datetime import datetime, timedelta

def generate_mock_clients(num_clients):
    #generates a dataframe of synthetic high net worth clients
    print(f"1. Generating {num_clients} Client Profiles using Faker...")
    fake = Faker('fr_FR')
    clients_data = []
    risk_categories = ['conservative', 'moderate', 'aggressive']

    for client_id in range(1, num_clients + 1):
        clients_data.append({
            'client_id': client_id,
            'name': fake.name(),
            'email': fake.email(),
            'risk_profile': np.random.choice(risk_categories, p=[0.3, 0.4, 0.3])
        })

    return pd.DataFrame(clients_data)


#############################

import requests
import io

#############################

def get_asset_universe():
    #scrapes S&P 500 tickers and build the asset universe
    print('2. scraping S&P 500 tickers to build the asset universe...')
    url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
    headers = {'User-Agent': 'Mozilla/5.0'}

    response = requests.get(url, headers=headers)
    sp_500_table = pd.read_html(io.StringIO(response.text))[0]
    
    # Clean tickers for yfinance compatibility
    sp_500_table['Symbol'] = sp_500_table['Symbol'].str.replace('.', '-', regex=False)
    
    # Sector groups
    tech = sp_500_table[sp_500_table['GICS Sector'] == 'Information Technology']['Symbol'].tolist()
    staples = sp_500_table[sp_500_table['GICS Sector'] == 'Consumer Staples']['Symbol'].tolist()
    financials = sp_500_table[sp_500_table['GICS Sector'] == 'Financials']['Symbol'].tolist()

    # Build the dictionary
    universe = {
        'conservative': {
            'etfs': ['TLT', 'AGG', 'GLD', 'BND'],
            'stocks': random.sample(staples, min(len(staples), 20))
        },
        'moderate': {
            'etfs': ['SPY', 'VOO', 'DIA'],
            'stocks': random.sample(financials, min(len(financials), 20))
        },
        'aggressive': {
            'etfs': ['QQQ', 'ARKK', 'VGT'],
            'stocks': random.sample(tech, min(len(tech), 20))
        }
    }
    return universe


#########################

def generate_portfolios(df_clients, asset_universe):
    """Assigns assets to each client based on their risk profile."""
    print("3. Generating customized portfolios for each client...")
    
    portfolio_data = []
    
    for _, client in df_clients.iterrows():
        client_id = client['client_id']
        risk = client['risk_profile']

        # 1. Determine allocation counts based on risk theory
        if risk == 'conservative':
            num_etfs = random.randint(3, 4)
            num_stocks = random.randint(1, 2)
        elif risk == 'moderate':
            num_etfs = random.randint(2, 3)
            num_stocks = random.randint(3, 5)
        else: # aggressive
            num_etfs = random.randint(1, 2)
            num_stocks = random.randint(4, 7)
        
        # 2. Sample from the scraped universe
        chosen_etfs = random.sample(asset_universe[risk]['etfs'], num_etfs)
        chosen_stocks = random.sample(asset_universe[risk]['stocks'], num_stocks)

        # 3. Build the data rows
        for ticker in chosen_etfs:
            portfolio_data.append({
                'client_id': client_id,
                'ticker': ticker,
                'quantity': random.randint(100, 500),
                'asset_type': 'ETF'
            })

        for ticker in chosen_stocks:
            portfolio_data.append({
                'client_id': client_id,
                'ticker': ticker,
                'quantity': random.randint(10, 100),
                'asset_type': 'Single Stock' 
            })

    return pd.DataFrame(portfolio_data)



########################

def fetch_market_data(tickers):
    print("4. Fetching 6-Month Market History via yfinance...")
    end_date = datetime.today()
    start_date = end_date - timedelta(days=180)
    df = yf.download(tickers, start=start_date, end=end_date)['Close']
    df = df.reset_index().melt(id_vars=['Date'], var_name='ticker', value_name='price')
    df.rename(columns={'Date': 'date'}, inplace=True)
    df['date'] = df['date'].dt.strftime('%Y-%m-%d')
    return df