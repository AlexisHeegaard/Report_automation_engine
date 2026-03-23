# Private Banking Portfolio Automation Engine

## project overview
This project is an end-to-end automated reporting pipeline designed for a private banking/wealth management environment
It automates the extraction of financial data, calculates key performance metrics, and generates customized client reports in both PDF and PowerPoint formats

## skills Highlithed
* **Database:** SQLite, SQL (Pushdown Computation, JOINs, Aggregations)
* **Data Processing:** Python, pandas NumPy, Time-Series Analysis
* **Financial API:** `yfinance`
* **Automation and Visualization:** Matplotlib, `python-pptx`, `pdfpages`, `os` file management

## Architecture and Workflow

**1. Data Engineering**
* synthesizes a relational database (`client_data.db`) mapping client to their specific asset portfolios
* Automatically retrieve 6 months of historical market data via the Yahoo Finance API

**2. Financial Analytics Engine**
* Reconstructs daily portfolio net worth by executing an optimized SQL JOIN between  static holding and dynamic market prices
* leverages Pandas to calculate standard financial metrics, including **6-Month ROI** and **Annualized Volatility**

**3. automated reporting**
* **Batch Processing:** Iterates through the database to generate individualized reporting materials.
* **PDF Tear Sheets:** Generates automated PDF factsheets featuring Core-Satellite allocation pie charts and 6-month equity curves.
* **PowerPoint Generation:** Dynamically feeds client variables (Name, Risk Profile, ROI, Value) and customized visuals into `.pptx` slides for Wealth Managers to use in direct client meetings.