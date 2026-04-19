import streamlit as st
import pickle
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

# Load model
model = pickle.load(open("model.pkl", "rb"))

st.set_page_config(page_title="LoanLens AI", layout="wide")

# ---------- DARK UI ----------
st.markdown("""
<style>
.stApp { background-color: #0b1220; }
label { color: #cbd5e1 !important; }

.stNumberInput input, div[data-baseweb="select"] > div {
    background-color: #1e293b !important;
    color: white !important;
    border-radius: 8px !important;
}

.stButton>button {
    background: linear-gradient(135deg, #2563eb, #1d4ed8);
    color: white;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.markdown("""
<h1 style='text-align:center; color:#60a5fa;'>🚀 LoanLens AI</h1>
<p style='text-align:center; color:#94a3b8;'>Advanced Loan Decision & Financial Analytics System</p>
<hr>
""", unsafe_allow_html=True)

# ---------- FORM ----------
st.subheader("📋 Applicant Information")

with st.form("form"):

    col1, col2, col3 = st.columns(3)

    with col1:
        gender = st.selectbox("Gender", ["Male", "Female"])
        married = st.selectbox("Married", ["Yes", "No"])

    with col2:
        education = st.selectbox("Education", ["Graduate", "Not Graduate"])
        self_emp = st.selectbox("Self Employed", ["Yes", "No"])

    with col3:
        dependents = st.selectbox("Dependents", [0,1,2,3])

    st.markdown("### 💰 Financial Details")

    col4, col5, col6 = st.columns(3)

    with col4:
        income = st.number_input("Applicant Income", min_value=0)

    with col5:
        loan = st.number_input("Loan Amount", min_value=0)

    with col6:
        cibil = st.slider("CIBIL Score", 300, 900, 650)

    col7, col8 = st.columns(2)

    with col7:
        emi = st.number_input("Existing EMIs", min_value=0)

    with col8:
        loan_term = st.selectbox("Loan Duration (Years)", [1,2,3,5,10,15,20])

    submit = st.form_submit_button("🚀 Analyze Application")

# ---------- ANALYSIS ----------
if submit:

    credit = 1 if cibil >= 650 else 0
    ratio = income / (loan + 1)
    risk = loan / (income + 1)
    emi_ratio = emi / (income + 1)

    features = [[income, loan, credit, ratio, risk, emi, loan_term]]

    pred = model.predict(features)[0]
    prob = model.predict_proba(features)[0][1]
    score = int(prob * 100)

    # Financial health
    financial_health = int((income / (loan + emi + 1)) * 100)
    if financial_health > 100:
        financial_health = 100

    # Risk category
    if risk < 0.3:
        category = "Low Risk 🟢"
    elif risk < 0.6:
        category = "Medium Risk 🟡"
    else:
        category = "High Risk 🔴"

    st.markdown("## 📊 LoanLens Analytics Dashboard")

    # ---------- METRICS ----------
    c1, c2, c3 = st.columns(3)
    c1.metric("Loan Score", score)
    c2.metric("Risk Level", category)
    c3.metric("Approval Chance", f"{round(prob*100,2)}%")

    # ---------- GAUGE ----------
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={'text': "Loan Score"},
        gauge={
            'axis': {'range': [0, 100]},
            'steps': [
                {'range': [0, 40], 'color': "#ef4444"},
                {'range': [40, 70], 'color': "#facc15"},
                {'range': [70, 100], 'color': "#22c55e"},
            ]
        }
    ))
    st.plotly_chart(fig, use_container_width=True)

    # ---------- CHARTS ----------
    colA, colB = st.columns(2)

    with colA:
        fig_prob = px.bar(
            x=["Approved", "Rejected"],
            y=[prob, 1-prob],
            text=[f"{prob:.2f}", f"{1-prob:.2f}"],
            color=["Approved", "Rejected"],
            color_discrete_sequence=["#22c55e", "#ef4444"]
        )
        st.plotly_chart(fig_prob, use_container_width=True)

    with colB:
        df_compare = pd.DataFrame({
            "Type": ["Income", "Loan", "EMI"],
            "Amount": [income, loan, emi]
        })
        fig_compare = px.bar(df_compare, x="Type", y="Amount", color="Type", text="Amount")
        st.plotly_chart(fig_compare, use_container_width=True)

    # Trend
    st.markdown("### 📈 Financial Trend")
    trend_df = pd.DataFrame({
        "Month": ["Jan","Feb","Mar","Apr","May","Jun"],
        "Income": [income]*6,
        "EMI": [emi]*6,
        "Loan": [loan/6]*6
    })
    fig_trend = px.line(trend_df, x="Month", y=["Income","EMI","Loan"])
    st.plotly_chart(fig_trend, use_container_width=True)

    # Debt ratio
    st.markdown("### 📊 Debt-to-Income Ratio")
    dti = emi / (income + 1)

    dti_df = pd.DataFrame({
        "Category": ["Debt", "Remaining Income"],
        "Value": [dti, 1-dti]
    })
    fig_dti = px.pie(dti_df, names="Category", values="Value")
    st.plotly_chart(fig_dti, use_container_width=True)

    # Financial health
    st.markdown("### 🧠 Financial Health Score")
    st.progress(financial_health)
    st.write(f"Score: {financial_health}/100")

    # ---------- EXPLANATION ----------
    st.markdown("### 🤖 AI Insights")

    explanation = []

    if pred == 1:
        explanation.append("Loan is likely to be approved.")
    else:
        explanation.append("Loan may be rejected.")

    if cibil >= 750:
        explanation.append("Excellent credit score.")
    elif cibil >= 650:
        explanation.append("Good credit score.")
    else:
        explanation.append("Low credit score.")

    if emi_ratio > 0.4:
        explanation.append("High EMI burden.")
    else:
        explanation.append("Manageable EMI load.")

    if loan_term > 10:
        explanation.append("Long loan duration reduces EMI but increases total cost.")
    else:
        explanation.append("Short duration increases EMI but reduces interest.")

    for e in explanation:
        st.write("•", e)

    # Decision
    if pred == 1:
        decision = "Approved"
        st.success("✅ Loan Approved")
    else:
        decision = "Rejected"
        st.error("❌ Loan Rejected")

    # ---------- PDF ----------
    st.markdown("### 📄 Download Full Report")

    def create_pdf():
        doc = SimpleDocTemplate("loan_report.pdf")
        styles = getSampleStyleSheet()

        content = []
        content.append(Paragraph("LoanLens AI Report", styles["Title"]))
        content.append(Spacer(1, 10))

        content.append(Paragraph(f"Income: {income}", styles["Normal"]))
        content.append(Paragraph(f"Loan: {loan}", styles["Normal"]))
        content.append(Paragraph(f"CIBIL: {cibil}", styles["Normal"]))
        content.append(Paragraph(f"EMI: {emi}", styles["Normal"]))
        content.append(Paragraph(f"Duration: {loan_term}", styles["Normal"]))

        content.append(Paragraph(f"Score: {score}", styles["Normal"]))
        content.append(Paragraph(f"Decision: {decision}", styles["Normal"]))

        content.append(Spacer(1, 10))
        content.append(Paragraph("Insights:", styles["Heading2"]))

        for e in explanation:
            content.append(Paragraph(e, styles["Normal"]))

        doc.build(content)

        with open("loan_report.pdf", "rb") as f:
            return f.read()

    pdf = create_pdf()

    st.download_button("📥 Download Report", pdf, "LoanLens_Report.pdf")

# ---------- FOOTER ----------
st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:#94a3b8;'>Made by Yug & Shivam | LoanLens AI © 2026</p>",
    unsafe_allow_html=True
)