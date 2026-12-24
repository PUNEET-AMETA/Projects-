
import streamlit as st
import sys
import re
import html
import pandas as pd
import plotly.express as px

from pathlib import Path
from sqlalchemy import text


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parent
SRC_DIR = PROJECT_DIR / "src"

sys.path.insert(0, str(SRC_DIR))

from database import engine
from assistant import run_assistant
from insights_engine import generate_business_insights


REPORT_PATH = PROJECT_DIR / "business_intelligence_report.md"


# ==================================================
# 2. HELPER FUNCTIONS
# ==================================================

def load_business_report():

    if REPORT_PATH.exists():
        return REPORT_PATH.read_text(encoding="utf-8")

    return None


def split_report_sections(report):

    sections = []
    current_title = "Report Overview"
    current_content = []

    for line in report.splitlines():

        if re.match(r"^#{1,3}\s+", line) or re.match(r"^\d+\.\s+[A-Z]", line):

            if current_content:
                sections.append({
                    "title": current_title,
                    "content": "\n".join(current_content).strip()
                })

            current_title = re.sub(
                r"^#{1,3}\s+|^\d+\.\s+",
                "",
                line
            ).strip()

            current_content = []

        else:
            current_content.append(line)

    if current_content:
        sections.append({
            "title": current_title,
            "content": "\n".join(current_content).strip()
        })

    return sections


def extract_key_findings(report):

    findings = []

    keywords = [
        "highest",
        "loss-making",
        "largest loss",
        "recommendation",
        "lowest",
        "best-performing",
        "most profitable"
    ]

    for line in report.splitlines():

        cleaned = line.strip()

        if not cleaned:
            continue

        if cleaned.startswith("#") or cleaned.startswith("|"):
            continue

        if cleaned.startswith("-") or cleaned.startswith("*"):
            cleaned = cleaned[1:].strip()

        if any(keyword in cleaned.lower() for keyword in keywords):

            if cleaned not in findings:
                findings.append(cleaned)

    return findings[:5]


def create_pdf_report(report):

    try:

        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer,
            Table,
            TableStyle
        )

        from io import BytesIO

    except ImportError:

        raise ImportError(
            "ReportLab is not installed. Run: pip install reportlab"
        )

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=48,
        bottomMargin=42
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=19,
        leading=24,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=18
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=14,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13,
        spaceAfter=7
    )

    bullet_style = ParagraphStyle(
        "ReportBullet",
        parent=body_style,
        leftIndent=14,
        firstLineIndent=-8
    )

    table_style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F1F5F9")
        ]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
    ])

    story = []

    story.append(
        Paragraph(
            "GLOBAL SUPERSTORE<br/>BUSINESS INTELLIGENCE REPORT",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Generated using MySQL Business Analytics",
            body_style
        )
    )

    story.append(Spacer(1, 12))

    lines = report.splitlines()
    index = 0

    while index < len(lines):

        line = lines[index].strip()

        if not line:
            index += 1
            continue

        # Markdown tables

        if line.startswith("|"):

            table_lines = []

            while index < len(lines) and lines[index].strip().startswith("|"):

                table_lines.append(lines[index].strip())
                index += 1

            table_data = []

            for table_line in table_lines:

                cells = [
                    cell.strip()
                    for cell in table_line.strip("|").split("|")
                ]

                if all(
                    re.fullmatch(r":?-{3,}:?", cell.replace(" ", ""))
                    for cell in cells
                ):
                    continue

                table_data.append([
                    Paragraph(
                        html.escape(cell),
                        body_style
                    )
                    for cell in cells
                ])

            if table_data:

                table = Table(
                    table_data,
                    repeatRows=1,
                    hAlign="LEFT"
                )

                table.setStyle(table_style)

                story.append(table)
                story.append(Spacer(1, 10))

            continue

        # Headings

        if line.startswith("#"):

            heading = re.sub(r"^#+\s*", "", line)

            story.append(
                Paragraph(
                    html.escape(heading),
                    heading_style
                )
            )

        # Bullet points

        elif line.startswith(("- ", "* ")):

            bullet_text = line[2:].strip()

            story.append(
                Paragraph(
                    "&#8226; " + html.escape(bullet_text),
                    bullet_style
                )
            )

        # Numbered lists

        elif re.match(r"^\d+\.\s+", line):

            story.append(
                Paragraph(
                    html.escape(line),
                    bullet_style
                )
            )

        # Normal paragraphs

        else:

            story.append(
                Paragraph(
                    html.escape(line),
                    body_style
                )
            )

        index += 1

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ==================================================
# 3. STREAMLIT PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Global Superstore | AI Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 4. CUSTOM DARK THEME
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    color-scheme: dark;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #0B1120;
    color: #E2E8F0;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

.hero {
    background: linear-gradient(120deg, #111C35, #1B3B68);
    padding: 34px;
    border: 1px solid #263B5C;
    border-radius: 18px;
    margin-bottom: 28px;
}

.hero h1 {
    color: #F8FAFC;
    font-size: 32px;
    font-weight: 800;
    margin-bottom: 8px;
}

.hero p {
    color: #A9BCD5;
    font-size: 15px;
    margin-bottom: 0;
}

.section-title {
    color: #F1F5F9;
    font-size: 21px;
    font-weight: 700;
    margin-top: 18px;
    margin-bottom: 18px;
}

div[data-testid="stMetric"] {
    background: #151F32;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #293951;
    box-shadow: 0 4px 15px rgba(0,0,0,0.15);
}

div[data-testid="stMetricLabel"] {
    color: #94A3B8;
    font-size: 13px;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #F8FAFC;
    font-size: 27px;
    font-weight: 800;
}

section[data-testid="stSidebar"] {
    background: #101A2C;
    border-right: 1px solid #293951;
}

section[data-testid="stSidebar"] * {
    color: #DCE6F3;
}

section[data-testid="stSidebar"] hr {
    border-color: #293951;
}

.stMarkdown, .stText, p, label {
    color: #CBD5E1;
}

h1, h2, h3, h4, h5 {
    color: #F8FAFC !important;
}

div[data-testid="stPlotlyChart"] {
    background: #151F32;
    border: 1px solid #293951;
    border-radius: 14px;
    padding: 10px;
}

.stButton > button {
    background: #1B2940;
    color: #E2E8F0;
    border: 1px solid #344761;
    border-radius: 9px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #263B5C;
    color: #FFFFFF;
    border-color: #3B82F6;
}

.stDownloadButton > button {
    background: #1D4ED8;
    color: #FFFFFF;
    border: 1px solid #3B82F6;
    border-radius: 9px;
    font-weight: 600;
}

.stDownloadButton > button:hover {
    background: #2563EB;
    color: #FFFFFF;
}

div[data-testid="stChatMessage"] {
    background: #151F32;
    border: 1px solid #293951;
    border-radius: 14px;
    padding: 14px;
}

div[data-testid="stChatInput"] {
    background: #151F32;
    border: 1px solid #344761;
    border-radius: 12px;
}

div[data-testid="stExpander"] {
    background: #151F32;
    border: 1px solid #293951;
    border-radius: 10px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #293951;
    border-radius: 10px;
}

hr {
    border-color: #293951 !important;
}

.footer {
    text-align: center;
    color: #64748B;
    font-size: 12px;
    padding: 25px 0 5px;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 5. MAIN HEADER
# ==================================================

st.markdown("""
<div class="hero">
    <h1>📊 Global Superstore AI</h1>

    <p>
        Intelligent Business Analytics Platform |
        Sales Intelligence · Predictive Analytics · AI Assistant
    </p>
</div>
""", unsafe_allow_html=True)


# ==================================================
# 6. DATABASE CONNECTION STATUS
# ==================================================

database_connected = False

try:

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    database_connected = True

except Exception:
    database_connected = False


# ==================================================
# 7. BUSINESS PERFORMANCE OVERVIEW
# ==================================================

st.markdown(
    '<div class="section-title">📈 Business Performance Overview</div>',
    unsafe_allow_html=True
)

try:

    with engine.connect() as connection:

        kpi = connection.execute(
            text("""
                SELECT
                    total_revenue,
                    total_profit,
                    total_orders,
                    total_customer,
                    profit_margin,
                    average_discount
                FROM vw_overall_kpis
            """)
        ).mappings().one()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Revenue",
        f"${float(kpi['total_revenue']):,.2f}"
    )

    col2.metric(
        "Total Profit",
        f"${float(kpi['total_profit']):,.2f}"
    )

    col3.metric(
        "Total Orders",
        f"{int(kpi['total_orders']):,}"
    )

    st.write("")

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Total Customers",
        f"{int(kpi['total_customer']):,}"
    )

    col5.metric(
        "Profit Margin",
        f"{float(kpi['profit_margin']):.2f}%"
    )

    col6.metric(
        "Average Discount",
        f"{float(kpi['average_discount']) * 100:.2f}%"
    )

except Exception as error:

    st.error(f"Unable to load business KPIs: {error}")


st.write("")


# ==================================================
# 8. CATEGORY AND MARKET ANALYTICS
# ==================================================

st.markdown(
    '<div class="section-title">📊 Sales & Market Analytics</div>',
    unsafe_allow_html=True
)

chart_col1, chart_col2 = st.columns(2, gap="large")


# --------------------------------------------------
# 8.1 REVENUE BY CATEGORY
# --------------------------------------------------

with chart_col1:

    st.markdown("#### Revenue by Category")

    try:

        with engine.connect() as connection:

            category_data = pd.read_sql(
                text("""
                    SELECT
                        category,
                        SUM(revenue) AS total_revenue
                    FROM vw_category_performance
                    GROUP BY category
                    ORDER BY total_revenue DESC
                """),
                connection
            )

        fig = px.bar(
            category_data,
            x="category",
            y="total_revenue",
            text_auto=".2s",
            color="category",
            color_discrete_sequence=[
                "#3B82F6",
                "#0EA5E9",
                "#14B8A6"
            ],
            labels={
                "category": "Category",
                "total_revenue": "Revenue ($)"
            }
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#151F32",
            plot_bgcolor="#151F32",
            showlegend=False,
            height=390,
            margin=dict(l=15, r=15, t=25, b=15),
            font=dict(family="Inter", color="#E2E8F0"),
            yaxis=dict(
                title="Revenue ($)",
                gridcolor="#293951",
                zerolinecolor="#344761"
            ),
            xaxis=dict(
                title=None,
                gridcolor="#293951"
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

    except Exception as error:

        st.warning(f"Category chart unavailable: {error}")


# --------------------------------------------------
# 8.2 PROFIT BY MARKET
# --------------------------------------------------

with chart_col2:

    st.markdown("#### Profit by Market")

    try:

        with engine.connect() as connection:

            market_data = pd.read_sql(
                text("""
                    SELECT
                        market,
                        SUM(profit) AS total_profit
                    FROM vw_market_regional_performance
                    GROUP BY market
                    ORDER BY total_profit DESC
                """),
                connection
            )

        fig = px.bar(
            market_data,
            x="market",
            y="total_profit",
            text_auto=".2s",
            color="market",
            color_discrete_sequence=px.colors.qualitative.Safe,
            labels={
                "market": "Market",
                "total_profit": "Profit ($)"
            }
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#151F32",
            plot_bgcolor="#151F32",
            showlegend=False,
            height=390,
            margin=dict(l=15, r=15, t=25, b=15),
            font=dict(family="Inter", color="#E2E8F0"),
            yaxis=dict(
                title="Profit ($)",
                gridcolor="#293951",
                zerolinecolor="#344761"
            ),
            xaxis=dict(
                title=None,
                gridcolor="#293951"
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

    except Exception as error:

        st.warning(f"Market chart unavailable: {error}")


# ==================================================
# 9. MONTHLY REVENUE TREND
# ==================================================

st.markdown(
    '<div class="section-title">📅 Revenue Trend Analysis</div>',
    unsafe_allow_html=True
)

st.markdown("#### Monthly Revenue — 2014")

try:

    with engine.connect() as connection:

        monthly_data = pd.read_sql(
            text("""
                SELECT
                    month,
                    SUM(revenue) AS total_revenue
                FROM vw_monthly_sales_trend
                WHERE month LIKE '2014-%'
                GROUP BY month
                ORDER BY month
            """),
            connection
        )

    fig = px.area(
        monthly_data,
        x="month",
        y="total_revenue",
        markers=True,
        labels={
            "month": "Month",
            "total_revenue": "Revenue ($)"
        }
    )

    fig.update_traces(
        line=dict(color="#3B82F6", width=3),
        fillcolor="rgba(37, 99, 235, 0.20)",
        marker=dict(size=8, color="#60A5FA"),
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Revenue: $%{y:,.2f}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#151F32",
        plot_bgcolor="#151F32",
        height=420,
        hovermode="x unified",
        margin=dict(l=15, r=15, t=20, b=15),
        font=dict(family="Inter", color="#E2E8F0"),
        xaxis=dict(
            title="Month",
            gridcolor="#293951"
        ),
        yaxis=dict(
            title="Revenue ($)",
            gridcolor="#293951"
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )

except Exception as error:

    st.warning(f"Monthly chart unavailable: {error}")


# ==================================================
# 10. AI-POWERED BUSINESS INSIGHTS
# ==================================================

st.divider()

st.markdown(
    '<div class="section-title">🧠 AI-Powered Business Insights & Recommendations</div>',
    unsafe_allow_html=True
)

st.caption(
    "Generate a structured business intelligence report "
    "using MySQL analytics and Python-based analysis."
)


if "business_insights" not in st.session_state:

    st.session_state.business_insights = load_business_report()


if st.button(
    "🚀 Generate Business Insights",
    use_container_width=True,
    key="generate_business_insights"
):

    with st.spinner("Analyzing business performance and generating report..."):

        try:

            insights = generate_business_insights()

            # Use the returned report if available.
            # Otherwise, load the Markdown file saved by insights_engine.py.

            if isinstance(insights, str) and insights.strip():

                st.session_state.business_insights = insights

            else:

                saved_report = load_business_report()

                if saved_report:

                    st.session_state.business_insights = saved_report

                else:

                    st.error(
                        "The report generator completed, but no report content was returned or saved."
                    )

        except Exception as error:

            st.error(
                f"Unable to generate business insights: {error}"
            )


# --------------------------------------------------
# 10.1 DISPLAY GENERATED REPORT
# --------------------------------------------------

if st.session_state.business_insights:

    report = st.session_state.business_insights

    st.markdown("---")

    st.success("Business Intelligence Report Generated Successfully")

    st.caption(
        "The report is based on the available historical business dataset."
    )

    # --------------------------------------------------
    # KEY BUSINESS FINDINGS
    # --------------------------------------------------

    st.markdown("### 🔍 Key Business Findings")

    findings = extract_key_findings(report)

    if findings:

        for finding in findings:

            st.info(finding)

    else:

        st.caption(
            "Key findings will appear here when they are available in the report."
        )

    st.markdown("---")

    # --------------------------------------------------
    # REPORT SECTIONS
    # --------------------------------------------------

    st.markdown("### 📑 Detailed Business Intelligence Report")

    report_sections = split_report_sections(report)

    for section_index, section in enumerate(report_sections):

        with st.expander(
            section["title"],
            expanded=(section_index == 0)
        ):

            st.markdown(
                section["content"],
                unsafe_allow_html=False
            )

    # --------------------------------------------------
    # FULL REPORT VIEW
    # --------------------------------------------------

    with st.expander("📄 View Complete Report", expanded=False):

        st.markdown(report)

    st.markdown("---")

    # --------------------------------------------------
    # REPORT DOWNLOADS
    # --------------------------------------------------

    st.markdown("### ⬇️ Download Business Intelligence Report")

    download_col1, download_col2, download_col3 = st.columns(3)

    with download_col1:

        st.download_button(
            label="⬇️ Download Markdown",
            data=report.encode("utf-8"),
            file_name="Global_Superstore_Business_Intelligence_Report.md",
            mime="text/markdown",
            use_container_width=True,
            key="download_business_report_md"
        )

    with download_col2:

        st.download_button(
            label="⬇️ Download TXT",
            data=report.encode("utf-8"),
            file_name="Global_Superstore_Business_Intelligence_Report.txt",
            mime="text/plain",
            use_container_width=True,
            key="download_business_report_txt"
        )

    with download_col3:

        try:

            pdf_data = create_pdf_report(report)

            st.download_button(
                label="⬇️ Download PDF",
                data=pdf_data,
                file_name="Global_Superstore_Business_Intelligence_Report.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="download_business_report_pdf"
            )

        except ImportError:

            st.warning(
                "PDF export requires ReportLab. Install it using: pip install reportlab"
            )

        except Exception as error:

            st.warning(f"PDF generation unavailable: {error}")


# ==================================================
# 11. AI BUSINESS INTELLIGENCE ASSISTANT
# ==================================================

st.divider()

st.markdown(
    '<div class="section-title">🤖 AI Business Intelligence Assistant</div>',
    unsafe_allow_html=True
)

st.caption(
    "Ask questions about your business data using natural language. "
    "The assistant can query MySQL or retrieve business knowledge."
)


# ==================================================
# 12. CHAT HISTORY INITIALIZATION
# ==================================================

if "chat_history" not in st.session_state:

    st.session_state.chat_history = []


# ==================================================
# 13. SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown("## ⚙️ Control Center")

    st.markdown("---")

    st.markdown("### Database Status")

    if database_connected:

        st.success("MySQL Connected")

    else:

        st.error("MySQL Disconnected")

    st.markdown("---")

    st.markdown("### 🤖 AI Architecture")

    st.markdown("""
    **Language Model**

    Groq — GPT-OSS-20B

    **Embeddings**

    all-MiniLM-L6-v2

    **Vector Database**

    ChromaDB

    **Business Database**

    MySQL

    **Analytics**

    Python · SQL · Pandas

    **Visualization**

    Plotly · Matplotlib

    **Frontend**

    Streamlit
    """)

    st.markdown("---")

    # CHAT MANAGEMENT

    st.markdown("### Chat Management")

    if st.button(
        "🗑️ Clear Chat History",
        use_container_width=True
    ):

        st.session_state.chat_history = []

        st.rerun()

    # CHAT HISTORY EXPORT

    if st.session_state.chat_history:

        chat_text = "GLOBAL SUPERSTORE AI - CHAT HISTORY\n"
        chat_text += "=" * 50 + "\n\n"

        for message in st.session_state.chat_history:

            if message["role"] == "user":

                chat_text += f"USER:\n{message['content']}\n\n"

            else:

                chat_text += "AI ASSISTANT:\n"
                chat_text += f"{message['content']}\n"

                if message.get("category"):

                    chat_text += (
                        f"Question Type: {message['category']}\n"
                    )

                chat_text += "\n"

            chat_text += "-" * 50 + "\n\n"

        st.download_button(
            label="⬇️ Download Chat History (TXT)",
            data=chat_text.encode("utf-8"),
            file_name="global_superstore_chat_history.txt",
            mime="text/plain",
            use_container_width=True,
            key="download_chat_history"
        )

    st.markdown("---")

    st.markdown("### 💡 Try These Questions")

    sample_questions = [

        "What is the total revenue of the business?",

        "Which category generates the highest revenue?",

        "Which sub-category has the highest profit?",

        "Who are the top 10 customers by revenue?",

        "Which market generates the highest profit?",

        "Which forecasting model performed best?",

        "Show monthly revenue trend for 2014"

    ]

    for sample in sample_questions:

        if st.button(
            sample,
            use_container_width=True
        ):

            st.session_state.selected_question = sample

            st.rerun()

    st.markdown("---")

    st.caption("Global Superstore AI Analytics")

    st.caption(
        "Developed with Python, SQL & Generative AI"
    )


# ==================================================
# 14. CHAT INPUT
# ==================================================

question = st.session_state.pop(
    "selected_question",
    None
)

chat_question = st.chat_input(
    "Ask anything about your business data..."
)

if chat_question:

    question = chat_question


# ==================================================
# 15. AI ASSISTANT EXECUTION
# ==================================================

if question:

    st.session_state.chat_history.append({

        "role": "user",

        "content": question

    })

    with st.spinner("🔍 Analyzing business data..."):

        try:

            result = run_assistant(question)

            st.session_state.chat_history.append({

                "role": "assistant",

                "content": result["answer"],

                "category": result.get("category"),

                "sql": result.get("sql"),

                "columns": result.get("columns", []),

                "rows": result.get("rows", []),

                "chart_path": result.get("chart_path"),

                "sources": result.get("sources", [])

            })

        except Exception as error:

            st.session_state.chat_history.append({

                "role": "assistant",

                "content": f"An error occurred: {error}"

            })

    st.rerun()


# ==================================================
# 16. DISPLAY CHAT HISTORY
# ==================================================

for message_index, message in enumerate(
    st.session_state.chat_history
):

    with st.chat_message(message["role"]):

        st.write(message["content"])

        if message["role"] == "assistant":

            # QUESTION CATEGORY

            if message.get("category"):

                st.caption(
                    f"Question Type: {message['category']}"
                )

            # GENERATED SQL

            if message.get("sql"):

                with st.expander("🧾 View Generated SQL"):

                    st.code(
                        message["sql"],
                        language="sql"
                    )

            # QUERY RESULTS + CSV DOWNLOAD

            if message.get("columns") and message.get("rows"):

                with st.expander(
                    "📋 View Query Results",
                    expanded=True
                ):

                    df = pd.DataFrame(
                        message["rows"],
                        columns=message["columns"]
                    )

                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True
                    )

                    csv_data = df.to_csv(
                        index=False
                    ).encode("utf-8")

                    st.download_button(
                        label="⬇️ Download Results (CSV)",
                        data=csv_data,
                        file_name="global_superstore_results.csv",
                        mime="text/csv",
                        key=f"csv_download_{message_index}"
                    )

            # GENERATED CHART + PNG DOWNLOAD

            if message.get("chart_path"):

                chart_path = Path(
                    message["chart_path"]
                )

                if chart_path.exists():

                    st.image(
                        str(chart_path),
                        caption="Generated Business Visualization",
                        use_container_width=True
                    )

                    with open(chart_path, "rb") as chart_file:

                        chart_data = chart_file.read()

                    st.download_button(
                        label="⬇️ Download Chart (PNG)",
                        data=chart_data,
                        file_name="global_superstore_chart.png",
                        mime="image/png",
                        key=f"chart_download_{message_index}"
                    )

            # RAG KNOWLEDGE SOURCES

            if message.get("sources"):

                with st.expander("📚 Knowledge Sources"):

                    for source in message["sources"]:

                        st.write(f"• {source}")


# ==================================================
# 17. FOOTER
# ==================================================

st.markdown("""
<div class="footer">
    Global Superstore AI Analytics Platform<br>
    Built using Python · MySQL · Machine Learning · RAG · Streamlit
</div>
""", unsafe_allow_html=True)
