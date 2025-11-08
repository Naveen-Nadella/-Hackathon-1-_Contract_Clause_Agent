import streamlit as st
import pandas as pd
import plotly.express as px
import os

# Import your modules for OCR and NLP
from src.ocr.ocr_extractor import extract_text_from_pdf
from src.nlp.clause_detection import detect_clauses
from src.nlp.risk_scorer import score_clauses, highlight_clauses

# -------------------------------
# Streamlit App Config
# -------------------------------
st.set_page_config(
    page_title="Contract Clause Risk Highlighter",
    layout="wide",
)

# -------------------------------
# Custom Dark Theme CSS & Sidebar
# -------------------------------
st.markdown("""
<style>
body {
    background-color: #0E1624;
    color: #E5E7EB;
    font-family: 'Segoe UI', Roboto, Arial, sans-serif;
}
[data-testid="stAppViewContainer"] {
    background-color: #0E1624;
    display: flex;
    justify-content: center;
    transition: margin-left 0.4s ease;
    padding: 3rem 2rem;
}
[data-testid="stSidebar"] {
    background-color: rgba(17, 24, 39, 0.88);
    color: #E5E7EB !important;
    backdrop-filter: blur(8px);
    border-right: 1px solid #1F2937;
    padding: 1.5rem 1rem !important;
    width: 250px !important;
    transition: all 0.4s ease-in-out;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("About This Tool")
st.sidebar.markdown("""
This Contract Clause Risk Highlighter helps you review contract documents efficiently.  
It identifies clauses, scores their potential risk, and provides a visual analysis  
to simplify contract due diligence.

**Steps:**
1. Upload your contract PDF  
2. View clause risk summary and highlights  
3. Download a detailed report
""")

# -------------------------------
# Main Section
# -------------------------------
st.title("Contract Clause Risk Highlighter")

uploaded_file = st.file_uploader("Upload a Contract PDF", type=["pdf"])
show_chart = st.checkbox("Show Risk Charts", value=True)

# -------------------------------
# Cached Processing Function
# -------------------------------
@st.cache_data(show_spinner=False)
def process_contract(file):
    text = extract_text_from_pdf(file)
    clauses = detect_clauses(text)
    risk_scored = score_clauses(clauses)
    return risk_scored

if uploaded_file:
    with st.spinner("Analyzing contract clauses... Please wait."):
        risk_scored = process_contract(uploaded_file)
        df = pd.DataFrame(risk_scored)

    risk_map = {"high": 1.0, "medium": 0.6, "low": 0.2}
    df["risk_numeric"] = df["risk"].map(risk_map)

    output_dir = "src/outputs"
    os.makedirs(output_dir, exist_ok=True)
    clean_name = uploaded_file.name.replace(" ", "_").replace(".pdf", "")
    report_path = os.path.join(output_dir, f"{clean_name}_risk_report.csv")
    df.to_csv(report_path, index=False)
    st.success(f"Detailed report saved: `{report_path}`")

    # Tabs layout for clean UI
    tab1, tab2, tab3 = st.tabs(["Summary", "Charts", "Highlights"])

    with tab1:
        st.subheader("Risk Summary Report")

        total_clauses = len(df)
        high_risk = (df["risk"] == "high").sum()
        medium_risk = (df["risk"] == "medium").sum()
        low_risk = (df["risk"] == "low").sum()
        overall_score = df["risk_numeric"].mean() if total_clauses > 0 else 0

        summary_data = {
            "Metric": ["Total Clauses", "High Risk", "Medium Risk", "Low Risk", "Overall Risk Score"],
            "Value": [total_clauses, high_risk, medium_risk, low_risk, f"{overall_score:.2f}"],
        }
        st.table(pd.DataFrame(summary_data))
        st.caption("Risk score = weighted average of clause severity (1.0 = High, 0.2 = Low).")

        # Download Button inside Tab 1
        st.download_button(
            label="Download Risk Summary (CSV)",
            data=df.to_csv(index=False),
            file_name="contract_risk_summary.csv",
            mime="text/csv",
        )

    with tab2:
        if show_chart:
            st.subheader("Risk Distribution")

            pie_fig = px.pie(
                df,
                names="risk",
                title="Risk Distribution by Severity",
                color="risk",
                color_discrete_map={"high": "#E57373", "medium": "#FFD54F", "low": "#81C784"},
            )
            st.plotly_chart(pie_fig, use_container_width=True)

            st.subheader("Clause Severity Breakdown")
            bar_fig = px.bar(
                df,
                x="clause",
                y="risk_numeric",
                color="risk",
                color_discrete_map={"high": "#E57373", "medium": "#FFD54F", "low": "#81C784"},
                labels={"risk_numeric": "Risk Severity", "clause": "Contract Clause"},
                title="Clause-wise Risk Levels"
            )
            bar_fig.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(bar_fig, use_container_width=True)

    with tab3:
        st.subheader("Detected Clauses and Explanations")

        # Add multiselect filter for risk levels
        selected_risks = st.multiselect(
            "Filter clauses by risk level",
            options=["High", "Medium", "Low"],
            default=["High", "Medium", "Low"]
        )
        selected_risks_lower = [r.lower() for r in selected_risks]

        color_map = {"high": "#E57373", "medium": "#FFD54F", "low": "#81C784"}

        # Filter DataFrame based on selection
        filtered_df = df[df["risk"].isin(selected_risks_lower)]

        for _, row in filtered_df.iterrows():
            clause = row["clause"]
            risk = row["risk"]
            color = color_map.get(risk.lower(), "#FFFFFF")

            st.markdown(
                f"""
                <div style="background-color:{color}; padding:10px; border-radius:8px; margin-bottom:6px;">
                <b>Risk Level:</b> {risk.capitalize()}<br>{clause}
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.expander("Explanation"):
                st.write(
                    f"This clause is categorized as **{risk.capitalize()} Risk** based on its wording and context.")
                st.caption("Review the language or negotiate safer terms if needed.")
else:
    st.info("Please upload a contract PDF to begin analysis.")
