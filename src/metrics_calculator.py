import pandas as pd
import numpy as np
import sqlite3
import os


#data extraction and transformation for further metrics calculation
def load_portfolio_data(db_path='../data/client_data.db'):
    """Extracts joined portfolio and market data from SQLite."""
    print("Connecting to database and extracting data...")
    conn = sqlite3.connect(db_path)
    
    # let SQL instead of python handles the basic but heavy multiplication of (quantity * price), more computitionally efficient
    query = """
    SELECT 
        p.client_id, 
        m.date, 
        SUM(p.quantity * m.price) AS daily_position_value
    FROM portfolios p
    JOIN market_data m ON p.ticker = m.ticker
    GROUP BY p.client_id, m.date
    ORDER BY p.client_id, m.date
    """
    df_daily = pd.read_sql(query, conn)
    df_clients = pd.read_sql("SELECT client_id, name, risk_profile FROM clients", conn)
    conn.close()
    return df_daily, df_clients

#df_daily is a time serie containing total portolio value evolution over time for each client

############################

def calculate_risk_return_metrics(client_data):
    """Calculates ROI, Volatility,sharpe ratio and Max Drawdown"""
    # 1. Total Return
    first_val = client_data['daily_position_value'].iloc[0]
    last_val = client_data['daily_position_value'].iloc[-1]
    total_return = (last_val - first_val) / first_val
    
    # 2. Volatility (Annualized)
    daily_returns = client_data['daily_position_value'].pct_change()
    volatility = daily_returns.std() * np.sqrt(252)

    # sharpe ratio
    #standard risk free rate of approx 2%, can be adjusted on current market conditions
    risk_free_rate = 0.02
    if volatility > 0:
        sharpe_ratio = (total_return - risk_free_rate) / volatility
    else:
        sharpe_ratio = 0

    # 3. Maximum Drawdown
    rolling_max = client_data['daily_position_value'].cummax()
    drawdown = (client_data['daily_position_value'] / rolling_max) - 1
    max_dd = drawdown.min()
    
    return pd.Series({
        'initial_value_$': first_val,
        'current_value_$': round(last_val, 2),
        '6mo_return_%': round(total_return * 100, 2),
        'annualized_volatility_%': round(volatility * 100, 2),
        'sharpe_ratio': round(sharpe_ratio, 2),
        'max_drawdown_%': round(max_dd * 100, 2)
    })


