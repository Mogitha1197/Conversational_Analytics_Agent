import sys
import sqlite3
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px

# PATHS 

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"
DB_PATH = BASE_DIR / "database" / "olist.db"

# DOWNLOAD DATABASE 

import requests

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

DATABASE_URL = "https://huggingface.co/datasets/mogitha1197/queryflow-database/resolve/main/olist.db"

if not DB_PATH.exists():
    try:
        with st.spinner("Downloading QueryFlow database..."):

            response = requests.get(
                DATABASE_URL,
                stream=True,
                timeout=(30, 600)
            )
            response.raise_for_status()

            temp_path = DB_PATH.with_suffix(".db.download")

            with open(temp_path, "wb") as file:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        file.write(chunk)

            if temp_path.stat().st_size == 0:
                raise Exception("Downloaded database is empty.")

            temp_path.replace(DB_PATH)

    except Exception as error:
        st.error(f"Database download failed: {error}")
        st.stop()

sys.path.insert(0, str(SRC_DIR))

from analytics_pipeline import run_analytics
from conversation_memory import ConversationMemory

# PAGE CONFIG 

st.set_page_config(
    page_title="QueryFlow | AI Analytics",
    page_icon="📊",
    layout="wide"
)

# SESSION STATE 

if "memory" not in st.session_state:
    st.session_state.memory = ConversationMemory(max_turns=5)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

# CUSTOM CSS 

st.markdown("""
<style>
    .stApp {
        background-color: #0b1120;
    }

    [data-testid="stSidebar"] {
        background-color: #111827;
        [data-testid="stVerticalBlock"] {
        gap: 0.7rem;}
    }

    .main-title {
        font-size: 34px;
        font-weight: 750;
        color: #4ef5ec;
        margin-bottom: 4px;
    }

    .subtitle {
        color: #f274be;
        font-size: 20px;
        margin-bottom: 25px;
    }

    .kpi-card {
    border: 1px solid #E6D6F0;
    border-radius: 16px;
    padding: 22px;
    box-shadow: 0 3px 12px rgba(88, 45, 120, 0.06);
    min-height: 125px;
    }

    .kpi-label {
    font-size: 20px;
    color: #382949;
    font-weight: 500;
   }

    .kpi-value {
    font-size: 25px;
    color: #382949;
    font-weight: 700;
    }

    div[data-testid="stMetricLabel"] {
        color: #94a3b8;
    }

    div[data-testid="stMetricValue"] {
        color: #f8fafc;
    }

    .section-title {
        font-size: 20px;
        font-weight: 650;
        color: #f8fafc;
        margin-top: 15px;
        margin-bottom: 15px;
    }

    .stChatMessage {
        border: 1px solid #263449;
        border-radius: 12px;
    }

    .stButton button {
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

#  KPI DATA 

@st.cache_data(ttl=300)
def get_dashboard_metrics():

    connection = sqlite3.connect(
        f"file:{DB_PATH.as_posix()}?mode=ro",
        uri=True
    )

    try:
        total_orders = pd.read_sql_query(
            "SELECT COUNT(DISTINCT order_id) AS value FROM orders",
            connection
        )["value"].iloc[0]

        total_revenue = pd.read_sql_query(
            "SELECT SUM(price) AS value FROM order_items",
            connection
        )["value"].iloc[0]

        average_rating = pd.read_sql_query(
            "SELECT AVG(review_score) AS value FROM reviews",
            connection
        )["value"].iloc[0]

        return {
            "orders": int(total_orders),
            "revenue": float(total_revenue or 0),
            "rating": float(average_rating or 0)
        }

    finally:
        connection.close()

#  SIDEBAR 

with st.sidebar:

    st.markdown(
        '<p style="color:#cf2d58; font-size:30px; font-weight:700; margin-top: 2px; margin-bottom:8px;">📊QUERYFLOW</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p style="color:#cf2d58; font-size:18px; font-weight:700; margin-bottom:8px;">AI Powered Analytics</p>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown(
    '<p style="color:#C084FC; font-size:20px; font-weight:700; margin-top: 2px;margin-bottom:8px;">Sample Queries to Explore</p>',
    unsafe_allow_html=True
    )

    suggested_questions = [
        "What is the total number of orders?",
        "Which are the top 5 product categories by revenue?",
        "What is the average review score?",
        "Who are the top 10 sellers by revenue?",
        "How many orders were placed each month in 2018?",
        "Which states have the most customers?"
    ]

    for index, example in enumerate(suggested_questions):

        if st.button(
            example,
            key=f"suggestion_{index}",
            use_container_width=True
        ):
            st.session_state.pending_question = example

    st.divider()

    st.markdown(
       '<p style="color:#dbde4b; font-size:20px; font-weight:700; margin-bottom:8px;">Conversion Knowledge Base</p>',
       unsafe_allow_html=True
       )

    st.caption(
        f"{len(st.session_state.memory.get_history())} "
        "successful interactions stored"
    )

    if st.button(
        "🗑️ Clear Conversation",
        use_container_width=True
    ):
        st.session_state.memory.clear()
        st.session_state.messages = []
        st.session_state.pending_question = None
        st.rerun()

    st.divider()


#  HEADER 

st.markdown(
    '<div class="main-title" style"">Conversational Analytics</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle" style="">'
    'Ask questions. Explore business data. Discover insights.'
    '</div>',
    unsafe_allow_html=True
)

#  KPI DASHBOARD 
def display_kpi(title, value, color):

    st.markdown(
        f"""
        <div class="kpi-card" style="background-color: {color};">
            <div class="kpi-label">{title}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


st.markdown(
    '<div style="font-size:26px; font-weight:650; color:#f8fafc; margin-bottom:20px;">Dashboard Overview</div>',
    unsafe_allow_html=True
)

metrics = get_dashboard_metrics()

if metrics:

    col1, col2, col3 = st.columns(3)

    with col1:
        display_kpi(
            "Total Orders",
            f"{metrics['orders']:,}",
            "#F48CE6"
        )

    with col2:
        display_kpi(
            "Total Product Revenue",
            f"₹{metrics['revenue']:,.2f}",
            "#E4B772"
        )

    with col3:
        display_kpi(
            "Average Review Score",
            f"{metrics['rating']:.2f} / 5",
            "#89DF7D"
        )

else:
    st.warning("Database not found. Run the database setup script first.")

st.divider()
#  CHART FUNCTION 

def display_chart(df, chart_key):

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    category_columns = [
        col for col in df.columns
        if col not in numeric_columns
    ]

    if not numeric_columns or not category_columns:
        return

    with st.expander("📈 Visualize Results"):

        col1, col2 = st.columns(2)

        with col1:
            chart_type = st.selectbox(
                "Chart Type",
                ["Bar", "Line", "Pie"],
                key=f"type_{chart_key}"
            )

        with col2:
            x_column = st.selectbox(
                "Category",
                category_columns,
                key=f"x_{chart_key}"
            )

        y_column = st.selectbox(
            "Value",
            numeric_columns,
            key=f"y_{chart_key}"
        )

        if chart_type == "Bar":

            fig = px.bar(
                df,
                x=x_column,
                y=y_column,
                title=f"{y_column} by {x_column}",
                template="plotly_dark"
            )

        elif chart_type == "Line":

            fig = px.line(
                df,
                x=x_column,
                y=y_column,
                title=f"{y_column} by {x_column}",
                markers=True,
                template="plotly_dark"
            )

        else:

            fig = px.pie(
                df,
                names=x_column,
                values=y_column,
                title=f"{y_column} Distribution",
                template="plotly_dark"
            )

        fig.update_layout(
            paper_bgcolor="#172033",
            plot_bgcolor="#172033",
            font_color="#f8fafc"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

#  DISPLAY CHAT HISTORY 
st.markdown(
    '<div class="section-title" style="font-size:26px; font-weight:650; color:#4ef5ec; margin-bottom:20px;"'
    '>Analytics Assistant</div>',
    unsafe_allow_html=True
)

for index, message in enumerate(st.session_state.messages):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            if message.get("sql"):

                with st.expander("View Generated SQL"):
                    st.code(
                        message["sql"],
                        language="sql"
                    )

            if message.get("rows"):

                df = pd.DataFrame(message["rows"])

                st.dataframe(
                    df,
                    use_container_width=True
                )

                csv_data = df.to_csv(index=False).encode("utf-8")

                st.download_button(
                    "⬇️ Download CSV",
                    data=csv_data,
                    file_name=f"analytics_result_{index}.csv",
                    mime="text/csv",
                    key=f"download_{index}"
                )

                display_chart(df, f"history_{index}")

            if message.get("explanation"):

                with st.expander("SQL Explanation"):
                    st.write(message["explanation"])

            if message.get("assumptions"):

                with st.expander("Assumptions"):
                    for item in message["assumptions"]:
                        st.write("•", item)

#  USER INPUT 

question = st.chat_input(
    "Ask anything about your e-commerce data..."
)

if st.session_state.pending_question:

    question = st.session_state.pending_question
    st.session_state.pending_question = None

#  PROCESS QUESTION 

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Analyzing your data..."):

            try:

                result = run_analytics(
                    question,
                    st.session_state.memory
                )

                if result["success"]:

                    st.success("Analysis completed successfully!")

                    response_text = (
                        f"**{result['message']}**\n\n"
                        f"**Explanation:** {result['explanation']}"
                    )

                    st.markdown(response_text)

                    df = pd.DataFrame(result["rows"])

                    if not df.empty:

                        st.subheader("Query Results")

                        st.dataframe(
                            df,
                            use_container_width=True
                        )

                        csv_data = df.to_csv(
                            index=False
                        ).encode("utf-8")

                        st.download_button(
                            "⬇️ Download CSV",
                            data=csv_data,
                            file_name="analytics_results.csv",
                            mime="text/csv",
                            key=f"download_current_{len(st.session_state.messages)}"
                        )

                        display_chart(
                            df,
                            f"current_{len(st.session_state.messages)}"
                        )

                    with st.expander("View Generated SQL"):
                        st.code(
                            result["sql"],
                            language="sql"
                        )

                    with st.expander("SQL Explanation"):
                        st.write(result["explanation"])

                    if result["assumptions"]:

                        with st.expander("Assumptions"):
                            for item in result["assumptions"]:
                                st.write("•", item)

                    assistant_content = response_text

                else:

                    st.error(result["message"])

                    if result["sql"]:
                        with st.expander("Generated SQL"):
                            st.code(
                                result["sql"],
                                language="sql"
                            )

                    assistant_content = (
                        f"Unable to complete the query. "
                        f"{result['message']}"
                    )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": assistant_content,
                    "sql": result["sql"],
                    "rows": result["rows"],
                    "explanation": result["explanation"],
                    "assumptions": result["assumptions"]
                })

            except Exception as error:

                error_message = f"An error occurred: {error}"

                st.error(error_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message,
                    "sql": "",
                    "rows": [],
                    "explanation": "",
                    "assumptions": []
                })