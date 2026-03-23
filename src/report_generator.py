import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import os

def get_client_data(db_path='../data/client_data.db'):
    #extracts the necesaryy data for the report from the database
    conn = sqlite3.connect(db_path)
    clients = pd.read_sql("SELECT * FROM clients", conn)
    portfolios = pd.read_sql("SELECT * FROM portfolios", conn)
    market = pd.read_sql("SELECT * FROM market_data", conn)
    metrics = pd.read_sql("SELECT * FROM metrics_report", conn)
    conn.close()
    return clients, portfolios, market, metrics


#build the function to take a client id as main input, the function then genrate the pdf report
#a loop comes afterward in notebooks to automate report generation for all id's
def generate_client_pdf_report(client_id, df_portfolio, df_market, df_metrics, output_folder):

    # 1. Gather Client Info from the metrics table
    client_row = df_metrics[df_metrics['client_id'] == client_id].iloc[0]
    name = client_row['name']
    risk = client_row['risk_profile'].capitalize()
    
    # 2. Filter Portfolio & Market Data fo the specific client
    df_client_portfolio = df_portfolio[df_portfolio['client_id'] == client_id]
    if df_client_portfolio.empty:
        return False

    # 3. Prepare Allocation (the Pie Chart)
    latest_date = df_market['date'].max()
    df_latest = df_market[df_market['date'] == latest_date]
    df_alloc = pd.merge(df_client_portfolio, df_latest, on='ticker')
    df_alloc['value'] = df_alloc['quantity'] * df_alloc['price']
    df_pie = df_alloc.groupby('asset_type')['value'].sum()

    # 4. Prepare Trend (Line Chart)
    df_hist = pd.merge(df_market, df_client_portfolio, on='ticker')
    df_hist['daily_val'] = df_hist['price'] * df_hist['quantity']
    df_trend = df_hist.groupby('date')['daily_val'].sum().reset_index()
    df_trend['date'] = pd.to_datetime(df_trend['date'])

    # 5. Create PDF
    pdf_filename = f"{output_folder}/Report_{client_id}_{name.replace(' ', '_')}.pdf"
    
    with PdfPages(pdf_filename) as pdf:
        fig = plt.figure(figsize=(14, 10))
        
        # Add a "Dashboard" Header with Metrics from your SQL table
        header_text = (
            f"Portfolio Tear Sheet: {name} | Profile: {risk}\n"
            f"6-Mo Return: {client_row['6mo_return_%']}% | "
            f"Sharpe Ratio: {client_row['sharpe_ratio']} | "
            f"Max Drawdown: {client_row['max_drawdown_%']}%"
        )
        fig.suptitle(header_text, fontsize=16, fontweight='bold', y=0.95)

        # Plot 1: Pie Chart (Allocation)
        ax1 = plt.subplot(2, 2, 1)
        ax1.pie(df_pie, labels=df_pie.index, autopct='%1.1f%%', startangle=90, colors=['#4C72B0', '#55A868'])
        ax1.set_title("Asset Allocation", fontsize=12)

        # Plot 2: Line Chart (Equity Curve)
        ax2 = plt.subplot(2, 1, 2)
        ax2.plot(df_trend['date'], df_trend['daily_val'], color='#C44E52', linewidth=2)
        ax2.fill_between(df_trend['date'], df_trend['daily_val'], color='#C44E52', alpha=0.1)
        ax2.set_title("Historical Performance (6 Months)", fontsize=12)
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout(rect=[0, 0.03, 1, 0.95])
        pdf.savefig(fig)
        plt.close(fig) # Memory management!
        
    return pdf_filename
    
