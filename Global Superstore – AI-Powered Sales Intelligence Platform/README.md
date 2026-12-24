# Global Superstore – AI-Powered Sales Intelligence Platform

An end-to-end **Business Intelligence, Predictive Analytics, and Generative AI** platform built using Python, SQL, MySQL, Power BI, Streamlit, Machine Learning, and Retrieval-Augmented Generation (RAG).

The platform transforms historical sales data into actionable business insights through interactive dashboards, sales forecasting, automated business intelligence reports, and an AI-powered assistant.

---

## Project Overview

The project analyzes the Global Superstore dataset to understand business performance across sales, profitability, customers, products, discounts, shipping, and geographical markets.

It combines traditional business intelligence with machine learning and Generative AI to enable data-driven decision-making and natural-language business queries.

## Key Features

- **Data Analysis:** Analyzed 51K+ transactions using Python, SQL, Pandas, and MySQL.
- **Power BI Dashboards:** Interactive dashboards covering executive KPIs, transaction performance, sales analysis, customer intelligence, and predictive analytics.
- **Sales Forecasting:** Implemented and evaluated Seasonal Naive, Random Forest, XGBoost, and SARIMA models.
- **AI Business Assistant:** Hybrid RAG and Text-to-SQL architecture for answering natural-language business questions.
- **Vector Search:** Integrated ChromaDB with Sentence Transformers for semantic document retrieval.
- **Automated Business Reports:** Generated analytical reports with business insights and recommendations.
- **Streamlit Application:** Interactive interface with KPI cards, visualizations, AI chat, and report downloads.

---

## Project Screenshots

### 1. Dashborad 1

![Executive Overview](Screenshot/Screenshot%202026-12-24%20210225.png)

### 2. Dashborad 2

![Sales Analytics](Screenshot/Screenshot%202026-12-24%20210258.png)
![Sales Analytics](Screenshot/Screenshot%202026-12-24%20210332.png)


### 3. Streamlit – AI-Powered RAG

![AI-Powered RAG](Screenshot/Screenshot%202026-12-24%20210345.png)

---

## Dataset Overview

The project uses the Global Superstore historical sales dataset.

| Metric | Value |
|---|---:|
| Transaction Records | 51,290 |
| Unique Orders | 25,035 |
| Unique Customers | 1,590 |
| Total Revenue | $12.64 Million |
| Total Profit | $1.47 Million |
| Profit Margin | 11.61% |
| Average Discount | 14.3% |

**Dataset Period:** January 2011 – December 2014

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python, SQL |
| Data Analysis | Pandas, NumPy |
| Database | MySQL |
| Visualization | Power BI, Streamlit, Plotly, Matplotlib |
| Machine Learning | Scikit-learn, Random Forest, XGBoost |
| Time Series Forecasting | SARIMA |
| Generative AI | Groq LLM, RAG, Text-to-SQL |
| Embeddings | Sentence Transformers |
| Vector Database | ChromaDB |
| Application | Streamlit |
| Version Control | Git, GitHub |

---

## Power BI Dashboards

The Power BI solution contains five analytical pages:

1. **Executive Overview:** Revenue, profit, orders, customers, and overall business KPIs.
2. **Transaction Performance:** Transaction-level trends and operational performance.
3. **Sales Performance Analysis:** Category, sub-category, market, and regional performance.
4. **Customer Intelligence:** Customer profitability, repeat purchasing, and customer analysis.
5. **Predictive Analytics:** Historical sales trends and forecasting model evaluation.

## Sales Forecasting

Four forecasting approaches were implemented and evaluated using 2014 as the holdout period.

### Model Performance

| Model | MAE | RMSE | MAPE |
|---|---:|---:|---:|
| Seasonal Naive | 74,509.97 | 90,875.61 | 19.44% |
| Random Forest | 68,747.53 | 82,075.66 | 17.56% |
| XGBoost | 68,431.16 | 80,145.64 | 18.42% |
| **SARIMA** | **40,765.92** | **56,071.18** | **9.51%** |

**Best Performing Model: SARIMA**

SARIMA achieved the lowest forecasting errors, with a MAPE of 9.51% on the 2014 holdout dataset.

---

## AI-Powered Business Assistant

The platform integrates a hybrid AI assistant combining **Retrieval-Augmented Generation (RAG)** and **Text-to-SQL**.

### Text-to-SQL

- Converts natural-language business questions into SQL queries.
- Retrieves live analytical data from MySQL.
- Uses database schema information to generate context-aware queries.
- Executes validated read-only analytical queries.
- Generates natural-language responses and visualizations.

### Retrieval-Augmented Generation (RAG)

- Loads business documentation from Markdown knowledge-base files.
- Splits documents into smaller text chunks.
- Generates embeddings using `all-MiniLM-L6-v2`.
- Stores and retrieves relevant information through ChromaDB.
- Uses Groq LLM to generate context-aware answers.

### RAG Pipeline

```text
Knowledge Base (Markdown)
          |
          v
   Document Loading
          |
          v
    Text Chunking
          |
          v
  Sentence Transformers
          |
          v
     Embeddings
          |
          v
       ChromaDB
          |
          v
   Semantic Retrieval
          |
          v
       Groq LLM
          |
          v
    AI Response
```

### Hybrid Assistant Architecture

```text
       User Question
             |
             v
      Query Classification
             |
       +-----+-----+
       |           |
       v           v
    Text-to-SQL    RAG
       |           |
       v           v
     MySQL      ChromaDB
       |           |
       v           v
   SQL Results  Retrieved Context
       |           |
       +-----+-----+
             |
             v
       Groq LLM
             |
             v
      Natural Language
          Response
```

---

## Automated Business Intelligence Reports

The Streamlit application includes an automated reporting engine that retrieves business data from MySQL and generates structured analytical reports.

Reports cover:

- Category and sub-category performance.
- Discount and profitability analysis.
- Market and regional performance.
- Customer revenue and profitability.
- Business recommendations and key findings.

Supported report exports include Markdown, TXT, and PDF.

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
│   ├── get_schema.py
│   ├── assistant.py
│   ├── sql_generator.py
│   ├── sql_executor.py
│   ├── answer_generator.py
│   ├── chart_generator.py
│   ├── insights_engine.py
│   ├── load_documents.py
│   └── store_embeddings.py
│
├── notebooks/
│
├── chroma_db/
│
├── Screenshot/
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

*Note: The structure above represents the main project components. Additional files may be present in individual directories.*

---

## Installation and Setup

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd GlobalSuperstore_AI
```

### 2. Create a Conda Environment

```bash
conda create -n dev python=3.11
conda activate dev
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_NAME=global_superstore
GROQ_API_KEY=your_groq_api_key
```

**Important:** Never commit your `.env` file or expose database credentials and API keys on GitHub.

### 5. Configure MySQL

- Install and start MySQL Server.
- Create the `global_superstore` database.
- Import the dataset into the required tables.
- Configure the analytical SQL views used by the application.

### 6. Build the RAG Knowledge Base

Run the document-loading and embedding scripts:

```bash
python src/load_documents.py
python src/store_embeddings.py
```

### 7. Launch the Streamlit Application

```bash
streamlit run app.py
```

The application will be available at:

```text
http://localhost:8501
```

---

## Key Learnings

- End-to-end data analytics and business intelligence development.
- SQL querying, database integration, joins, and analytical views.
- Exploratory data analysis and business performance measurement.
- Interactive dashboard development using Power BI.
- Machine learning model development and evaluation.
- Time-series forecasting and performance comparison.
- Retrieval-Augmented Generation and semantic search.
- Natural-language-to-SQL integration.
- Building and deploying interactive applications with Streamlit.

---

## Future Enhancements

- Deploy the application to a cloud platform.
- Implement automated data refresh and pipeline scheduling.
- Add advanced forecasting and model monitoring.
- Improve AI assistant evaluation and SQL query validation.
- Integrate role-based authentication and access control.

---

## Author

**Puneet Ameta**

B.Tech – Computer Science and Engineering (AI & ML)

- **LinkedIn:** [linkedin.com/in/puneet-ameta](https://linkedin.com/in/puneet-ameta)
- **GitHub:** [github.com/PUNEET-AMETA](https://github.com/PUNEET-AMETA)
- **LeetCode:** [leetcode.com/u/PuneetAmeta](https://leetcode.com/u/PuneetAmeta)

---

*Developed as an end-to-end portfolio project demonstrating Data Analytics, Business Intelligence, Machine Learning, Predictive Analytics, and Generative AI integration.*

**Note:** Forecasting results are based on historical data from the supplied dataset and should not be interpreted as live business forecasts.
