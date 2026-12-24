# Global Superstore – AI-Powered Sales Intelligence Platform

An end-to-end **Business Intelligence, Predictive Analytics, and Generative AI** platform built using Python, MySQL, Power BI, Streamlit, and RAG.

## Project Overview

This project transforms Global Superstore sales data into actionable business insights through interactive dashboards, machine learning-based sales forecasting, automated reporting, and an AI-powered business assistant.

## Key Features

- **Data Analytics:** SQL-based analysis of sales, profit, customers, products, discounts, and regional performance.
- **Power BI Dashboards:** Interactive dashboards for executive KPIs, transaction performance, sales analysis, customer intelligence, and predictive analytics.
- **Sales Forecasting:** Comparison of Seasonal Naive, Random Forest, XGBoost, and SARIMA models.
- **AI Business Assistant:** Hybrid RAG and Text-to-SQL system for natural-language business queries.
- **Automated Reports:** Generates business intelligence reports with insights and recommendations.
- **Streamlit Application:** Interactive interface with KPI cards, visualizations, AI chat, and report exports.

## Dataset Overview

| Metric | Value |
|---|---:|
| Transactions | 51,290 |
| Orders | 25,035 |
| Customers | 1,590 |
| Revenue | $12.64M |
| Profit | $1.47M |
| Profit Margin | 11.61% |

**Dataset Period:** January 2011 – December 2014

## Technology Stack

- **Programming:** Python, SQL
- **Database:** MySQL
- **Visualization:** Power BI, Streamlit, Plotly, Matplotlib
- **Machine Learning:** Scikit-learn, Random Forest, XGBoost, SARIMA
- **Generative AI:** Groq LLM, RAG, Text-to-SQL
- **Vector Database:** ChromaDB
- **Embeddings:** Sentence Transformers (`all-MiniLM-L6-v2`)

## Sales Forecasting Results

| Model | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| Seasonal Naive | 74,509.97 | 90,875.61 | 19.44% |
| Random Forest | 68,747.53 | 82,075.66 | 17.56% |
| XGBoost | 68,431.16 | 80,145.64 | 18.42% |
| **SARIMA** | **40,765.92** | **56,071.18** | **9.51%** |

SARIMA achieved the best forecasting performance on the 2014 holdout dataset.

## Project Screenshots

Screenshots are stored in the `Screenshot/` directory. Image embeds will be added using their exact filenames after checking the repository.

## Project Structure

```text
GlobalSuperstore_AI/
│
├── data/
│   └── knowledge_base/
│       ├── database_schema.md
│       ├── business_metrics.md
│       ├── business_insights.md
│       └── forecasting_documentation.md
│
├── src/
│   ├── database.py
│   ├── assistant.py
│   ├── sql_generator.py
│   ├── sql_executor.py
│   ├── answer_generator.py
│   ├── chart_generator.py
│   └── insights_engine.py
│
├── notebooks/
├── chroma_db/
├── Screenshot/
├── app.py
├── requirements.txt
└── README.md
```

## Installation and Setup

1. Clone the repository:

```bash
git clone <YOUR_REPOSITORY_URL>
cd GlobalSuperstore_AI
```

2. Create and activate the environment:

```bash
conda create -n dev python=3.11
conda activate dev
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure your `.env` file:

```env
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_NAME=global_superstore
GROQ_API_KEY=your_groq_api_key
```

5. Configure the MySQL database and load the project tables and views.

6. Launch the Streamlit application:

```bash
streamlit run app.py
```

## Key Learnings

- End-to-end data analytics and business intelligence development.
- SQL database design, joins, views, and analytical queries.
- Machine learning model evaluation and time-series forecasting.
- Retrieval-Augmented Generation and Text-to-SQL integration.
- Building interactive applications and automated business reports.

---

**Note:** The forecasting evaluation uses historical data from the supplied dataset; it is not a live demand prediction service.
