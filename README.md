# QueryFlow – Conversational Analytics Agent

**Ask questions. Generate SQL. Discover insights.**

QueryFlow is an AI-powered conversational analytics platform that allows users to interact with e-commerce data using natural language instead of manually writing SQL queries.

Powered by Groq LLMs, Python and SQLite, QueryFlow converts business questions into SQL queries, validates them using SQL guardrails, executes them safely and presents the results through an interactive analytics dashboard.

##  Live Demo

**[Launch QueryFlow](https://conversationalanalyticsagent-jysfscwowv3le7mqz5virm.streamlit.app/)**

##  Project Overview

Traditional data analysis often requires users to understand SQL, database structures and query syntax.

QueryFlow simplifies this process by introducing a conversational interface where users can ask questions such as:

- What is the total number of orders?
- Which are the top 5 product categories by revenue?
- Who are the top 10 sellers by revenue?
- What is the average review score?
- How many orders were placed each month in 2018?

The system understands the question, generates an SQL query, validates it against predefined safety rules, executes it against the database and displays the results.

##  Key Features

### 1. Natural Language to SQL
- Converts natural-language questions into SQL queries using Groq LLMs.
- Generates queries based on the actual database schema.
- Provides query explanations and assumptions.

### 2. SQL Guardrails
- Allows only safe read-only queries.
- Blocks destructive SQL operations.
- Validates table and column names.
- Prevents multiple SQL statements.
- Enforces query result limits.
- Checks SQL validity before execution.

### 3. Query Execution
- Executes validated queries using SQLite.
- Uses read-only database connections.
- Implements query execution time limits.
- Restricts returned results.

### 4. Conversational Memory
- Maintains recent conversation history.
- Understands contextual follow-up questions.
- Uses previous questions and generated SQL to improve continuity.

### 5. Interactive Analytics Dashboard
- Displays key performance indicators.
- Visualizes analytical results using interactive charts.
- Supports bar, line and pie charts.
- Displays query results in tabular format.
- Allows result exports as CSV.

### 6. Cloud Deployment
- Hosted using Streamlit Community Cloud.
- SQLite database hosted separately on Hugging Face.
- Automatically downloads the database when required.
- Uses Streamlit Secrets to manage API credentials.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| LLM Integration | Groq API |
| LLM | OpenAI GPT-OSS-20B via Groq |
| Database | SQLite |
| Database Operations | SQLAlchemy |
| Data Processing | Pandas, NumPy |
| SQL Validation | SQLGlot |
| Frontend / UI | Streamlit |
| Data Visualization | Plotly |
| Environment Management | Python-dotenv |
| Database Hosting | Hugging Face Hub |
| Deployment | Streamlit Community Cloud |
| Version Control | Git and GitHub |

##  System Architecture

The application follows a modular Natural Language to SQL pipeline.

1. **User Input:** User enters an analytical question through the Streamlit interface.
2. **Conversation Context:** Previous interactions are retrieved when relevant.
3. **SQL Generation:** Groq LLM generates an SQL query using the database schema and business rules.
4. **SQL Validation:** SQLGlot and custom guardrails validate the generated query.
5. **Query Execution:** Validated queries are executed against the SQLite database.
6. **Result Processing:** Query results are converted into structured output.
7. **Visualization:** Streamlit and Plotly display results through tables, metrics and charts.

**Pipeline:**

User Question → Conversation Memory → Groq LLM → SQL Generation → SQL Guardrails → SQLite Execution → Results → Dashboard

##  Project Structure

```text
Conversational_Analytics_Agent/
│
├── .streamlit/
│   └── config.toml
│
├── data/
│   ├── raw/
│   └── processed/
│
├── database/
│   └── schema.json
│
├── src/
│   ├── analytics_pipeline.py
│   ├── conversation_memory.py
│   ├── db_setup.py
│   ├── nl_to_sql.py
│   ├── preprocess.py
│   ├── query_executor.py
│   ├── schema_inspector.py
│   ├── sql_guardrails.py
│   └── text_db.py
│
├── app.py
├── requirements.txt
├── .env
└── .gitignore
```

*Note: The SQLite database is hosted separately on Hugging Face and downloaded automatically when the deployed application needs it.*

##  Dataset

QueryFlow uses the **Brazilian E-Commerce Public Dataset by Olist**.

Dataset source: [Kaggle – Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

The dataset contains multiple relational tables covering:

- Customers
- Orders
- Order items
- Products
- Sellers
- Payments
- Reviews
- Geolocation
- Product category translations

These tables enable realistic business analytics involving joins, aggregations, filtering and grouping.

##  Installation and Setup

### Prerequisites

- Python 3.10 or later
- Git
- Groq API key

### 1. Clone the repository

```bash
git clone https://github.com/Mogitha1197/Conversational_Analytics_Agent.git

cd Conversational_Analytics_Agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
```

Get your API key from [Groq Console](https://console.groq.com/).

Never commit your actual `.env` file to GitHub.

### 5. Prepare the database

Download the Olist dataset from Kaggle and place the CSV files inside `data/raw/`.

Run the preprocessing script:

```bash
python src/preprocess.py
```

Create the SQLite database:

```bash
python src/db_setup.py
```

Generate the database schema:

```bash
python src/schema_inspector.py
```

### 6. Run the application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal.

##  Security and Reliability

QueryFlow implements multiple safeguards to improve query execution safety:

- SQL statement validation.
- Read-only SQLite connections.
- Blocking of destructive SQL commands.
- Table and column validation.
- Query execution timeouts.
- Maximum result row restrictions.
- Environment-based API key management.

These are application-level safeguards and should not be considered a complete production security solution.

##  Deployment

QueryFlow is deployed using **Streamlit Community Cloud**.

The deployment architecture consists of:

- **GitHub:** Application source code and version control.
- **Hugging Face Hub:** Hosted SQLite database.
- **Groq API:** Natural-language-to-SQL generation.
- **Streamlit Community Cloud:** Application hosting.

The deployed application retrieves the database from Hugging Face when it is not already available locally and accesses the Groq API using securely configured Streamlit Secrets.

##  Future Enhancements

- Support for multiple database connections.
- Advanced query optimization.
- Improved conversational context handling.
- More advanced analytical visualizations.
- User authentication and access control.
- Query history and downloadable reports.
- Caching and improved concurrent request handling.

##  Learning Outcomes

Through this project, I explored and implemented:

- Natural Language Processing and LLM integration.
- Text-to-SQL systems.
- Relational database management and SQL.
- SQL validation and execution safeguards.
- Python application architecture.
- Conversational memory.
- Interactive data visualization.
- API integration.
- Cloud deployment and environment management.
- Git and GitHub workflows.

##  Author

**Mogitha S.**

Artificial Intelligence and Data Science Student

[GitHub](https://github.com/Mogitha1197)

---

 If you find QueryFlow interesting, consider giving this repository a star!

**QueryFlow – Making data analytics conversational.**