
import streamlit as st
import pandas as pd
import joblib
import os
import sqlite3
import streamlit.components.v1 as components

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.units import inch
from io import BytesIO
from datetime import datetime


# ==================================================
# DATABASE CONFIGURATION
# ==================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(
    BASE_DIR,
    "prediction_history.db"
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "water_quality_final_model.pkl"
)


# ==================================================
# DATABASE FUNCTIONS
# ==================================================

def init_db():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prediction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            ph REAL,
            Hardness REAL,
            Solids REAL,
            Chloramines REAL,
            Sulfate REAL,
            Conductivity REAL,
            Organic_carbon REAL,
            Trihalomethanes REAL,
            Turbidity REAL,
            predicted_label TEXT,
            potable_probability REAL,
            non_potable_probability REAL,
            threshold REAL
        )
    """)

    conn.commit()
    conn.close()


def save_prediction(
    input_df,
    predicted_label,
    potable_probability,
    non_potable_probability,
    threshold
):

    row = input_df.iloc[0]

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO prediction_history (
            timestamp,
            ph,
            Hardness,
            Solids,
            Chloramines,
            Sulfate,
            Conductivity,
            Organic_carbon,
            Trihalomethanes,
            Turbidity,
            predicted_label,
            potable_probability,
            non_potable_probability,
            threshold
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        row["ph"],
        row["Hardness"],
        row["Solids"],
        row["Chloramines"],
        row["Sulfate"],
        row["Conductivity"],
        row["Organic_carbon"],
        row["Trihalomethanes"],
        row["Turbidity"],
        predicted_label,
        potable_probability,
        non_potable_probability,
        threshold
    ))

    conn.commit()
    conn.close()


def get_prediction_history():

    conn = sqlite3.connect(DB_PATH)

    history = pd.read_sql_query(
        "SELECT * FROM prediction_history ORDER BY id DESC",
        conn
    )

    conn.close()

    return history


# Initialize database
init_db()
def clear_prediction_history():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM prediction_history")

    cursor.execute("""
        DELETE FROM sqlite_sequence
        WHERE name = 'prediction_history'
    """)

    conn.commit()
    conn.close()

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="AquaSense | Water Quality Prediction",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

/* Main water-themed background */

.stApp {
    background:
        radial-gradient(circle at 12% 18%,
            rgba(255,255,255,0.85), transparent 22%),
        radial-gradient(circle at 88% 12%,
            rgba(117,213,226,0.22), transparent 25%),
        linear-gradient(145deg,
            #EAFBFC 0%, #D7F2F5 42%, #B9E4EB 100%);
    background-attachment: fixed;
    color: #173F52;
}

/* Water droplets */

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    opacity: 0.45;
    background-image:
        radial-gradient(ellipse at 82% 20%,
            rgba(255,255,255,0.85), transparent 9px),
        radial-gradient(ellipse at 91% 36%,
            rgba(255,255,255,0.8), transparent 8px),
        radial-gradient(ellipse at 72% 48%,
            rgba(255,255,255,0.75), transparent 7px),
        radial-gradient(ellipse at 18% 68%,
            rgba(255,255,255,0.7), transparent 9px),
        radial-gradient(ellipse at 94% 72%,
            rgba(255,255,255,0.8), transparent 7px);
}

/* Bottom water waves */

.stApp::after {
    content: "";
    position: fixed;
    bottom: 0;
    left: 0;
    width: 100%;
    height: 180px;
    pointer-events: none;
    z-index: 0;
    opacity: 0.55;
    background-image:
        radial-gradient(ellipse 85% 95% at 15% 100%,
            rgba(64,174,195,0.30) 0 55%, transparent 56%),
        radial-gradient(ellipse 75% 100% at 75% 110%,
            rgba(31,145,174,0.23) 0 55%, transparent 56%),
        radial-gradient(ellipse 80% 90% at 48% 120%,
            rgba(255,255,255,0.55) 0 55%, transparent 56%);
}

/* Main content */

.main .block-container {
    position: relative;
    z-index: 1;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* General text */

.stMarkdown h1,
.stMarkdown h2,
.stMarkdown h3,
.stMarkdown h4 {
    color: #104D68;
}

.stMarkdown p,
.stMarkdown li {
    color: #244B5D;
}

/* Main title */

.main-title {
    font-size: 42px;
    font-weight: 800;
    color: #064B68 !important;
    margin-bottom: 0;
    letter-spacing: -1px;
}

/* Subtitle */

.subtitle {
    font-size: 16px;
    color: #345F70 !important;
    margin-top: 5px;
    margin-bottom: 25px;
}

/* Section headings */

.section-title {
    font-size: 22px;
    font-weight: 700;
    color: #104D68 !important;
    margin-top: 15px;
    margin-bottom: 15px;
}

/* Input labels */

.stNumberInput label,
.stTextInput label,
.stSelectbox label,
[data-testid="stWidgetLabel"] {
    color: #173F52 !important;
    font-weight: 600 !important;
}

/* Input values */

.stNumberInput input,
.stTextInput input {
    color: #173F52 !important;
    background-color: #FFFFFF !important;
}

/* Buttons */

div.stButton > button,
div.stFormSubmitButton > button {
    background: linear-gradient(100deg, #1687A2, #126782);
    color: #FFFFFF !important;
    border-radius: 10px;
    border: none;
    padding: 11px 24px;
    font-weight: 650;
    transition: 0.2s ease;
}

div.stButton > button *,
div.stFormSubmitButton > button * {
    color: #FFFFFF !important;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background: #10566D;
    color: #FFFFFF !important;
    transform: translateY(-1px);
}

/* Prediction banner */

.prediction-banner {
    background: linear-gradient(110deg, #126782, #064B68);
    padding: 18px 22px;
    border-radius: 13px;
    margin-top: 12px;
    margin-bottom: 12px;
    box-shadow: 0 6px 18px rgba(18,103,130,0.15);
}

.stMarkdown p.prediction-result {
    color: #FFFFFF !important;
    font-size: 21px;
    font-weight: 800;
    margin: 0;
}

.stMarkdown p.prediction-description {
    color: #FFFFFF !important;
    font-size: 15px;
    line-height: 1.6;
    margin-top: 10px;
    margin-bottom: 0;
}

/* Important disclaimer */

.important-note {
    background: #E5F4F0;
    padding: 16px 19px;
    border-radius: 12px;
    color: #101C2C !important;
    font-size: 14px;
    font-weight: 500;
    line-height: 1.7;
    margin-top: 15px;
}

.important-note,
.important-note * {
    color: #101C2C !important;
}

/* Probability metrics */

[data-testid="stMetric"] {
    background: rgba(255,255,255,0.86);
    border: 1px solid rgba(255,255,255,0.9);
    border-radius: 12px;
    padding: 15px;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"],
[data-testid="stMetricDelta"] {
    color: #123F54 !important;
}

/* Prediction details table */

[data-testid="stTable"] {
    background: rgba(255,255,255,0.88);
    border-radius: 10px;
}

[data-testid="stTable"] table {
    background-color: #145B5B !important;
    border: 1px solid #247878 !important;
    border-radius: 10px;
    overflow: hidden;
}

[data-testid="stTable"] thead tr th {
    background-color: #0E494B !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border-bottom: 1px solid #397C79 !important;
}

[data-testid="stTable"] tbody tr td {
    background-color: #145B5B !important;
    color: #FFFFFF !important;
    border-bottom: 1px solid #397C79 !important;
    padding: 12px !important;
}

[data-testid="stTable"] tbody tr:hover td {
    background-color: #1B6B68 !important;
    color: #FFFFFF !important;
}

/* Model information */

.model-info-card {
    background: rgba(255,255,255,0.75);
    border: 1px solid rgba(20,91,91,0.18);
    border-radius: 12px;
    padding: 17px 20px;
    margin-top: 10px;
}

.model-info-item {
    color: #145B5B !important;
    font-size: 15px;
    line-height: 2;
}

/* About section */

.about-section {
    background: rgba(255,255,255,0.72);
    border: 1px solid rgba(20,91,91,0.16);
    border-radius: 12px;
    padding: 20px;
    margin-top: 10px;
}

/* Download buttons */

div[data-testid="stDownloadButton"] {
    margin-top: 28px;
    margin-bottom: 24px;
}

div[data-testid="stDownloadButton"] button {
    background: #0B2942 !important;
    color: #FFFFFF !important;
    border: 1px solid #0B2942 !important;
    border-radius: 10px !important;
    padding: 12px 24px !important;
    font-weight: 700 !important;
    min-height: 46px;
    transition: all 0.2s ease;
}

div[data-testid="stDownloadButton"] button:hover {
    background: #164B68 !important;
    border-color: #164B68 !important;
    transform: translateY(-2px);
    box-shadow: 0 5px 14px rgba(11, 41, 66, 0.18);
}

div[data-testid="stDownloadButton"] button * {
    color: #FFFFFF !important;
}

/* Footer */

.footer {
    text-align: center;
    color: #345F70 !important;
    font-size: 13px;
    margin-top: 40px;
    padding: 15px;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# LOAD FINAL MODEL
# ==================================================

@st.cache_resource
def load_model():

    if not os.path.exists(MODEL_PATH):
        return None

    return joblib.load(MODEL_PATH)


try:

    artifact = load_model()

except Exception as e:

    st.error(f"Unable to load the model: {e}")
    st.stop()


# ==================================================
# HEADER
# ==================================================

st.markdown(
    '<div class="main-title">💧 AquaSense</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'AI-Powered Water Quality Prediction System'
    '</div>',
    unsafe_allow_html=True
)

st.markdown("---")


# ==================================================
# MODEL AVAILABILITY CHECK
# ==================================================

if artifact is None:

    st.error(
        "Model file not found. Please place "
        "'water_quality_final_model.pkl' "
        "in the same folder as app.py."
    )

    st.stop()


model = artifact["model"]
threshold = float(artifact["threshold"])
features = artifact["features"]
class_mapping = artifact["class_mapping"]


# ==================================================
# WATER QUALITY INPUT SECTION
# ==================================================

st.markdown(
    '<div class="section-title">Enter Water Parameters</div>',
    unsafe_allow_html=True
)

st.write(
    "Enter the measured values of the water sample "
    "to obtain a machine-learning prediction."
)


# ==================================================
# INPUT FIELDS
# ==================================================

with st.form("water_quality_form"):

    st.markdown("### Physical and Chemical Parameters")

    col1, col2, col3 = st.columns(3)

    input_values = {}

    with col1:

        input_values["ph"] = st.number_input(
            "pH",
            min_value=0.0,
            max_value=14.0,
            value=7.0,
            step=0.1,
            help="pH scale: 0 to 14"
        )

        input_values["Hardness"] = st.number_input(
            "Hardness",
            min_value=0.0,
            value=200.0,
            step=1.0
        )

        input_values["Solids"] = st.number_input(
            "Solids",
            min_value=0.0,
            value=20000.0,
            step=100.0
        )

    with col2:

        input_values["Chloramines"] = st.number_input(
            "Chloramines",
            min_value=0.0,
            value=7.0,
            step=0.1
        )

        input_values["Sulfate"] = st.number_input(
            "Sulfate",
            min_value=0.0,
            value=300.0,
            step=1.0
        )

        input_values["Conductivity"] = st.number_input(
            "Conductivity",
            min_value=0.0,
            value=400.0,
            step=1.0
        )

    with col3:

        input_values["Organic_carbon"] = st.number_input(
            "Organic Carbon",
            min_value=0.0,
            value=10.0,
            step=0.1
        )

        input_values["Trihalomethanes"] = st.number_input(
            "Trihalomethanes",
            min_value=0.0,
            value=60.0,
            step=0.1
        )

        input_values["Turbidity"] = st.number_input(
            "Turbidity",
            min_value=0.0,
            value=3.0,
            step=0.1
        )

    st.markdown("---")

    submitted = st.form_submit_button(
        "🔍 Predict Water Quality"
    )


# ==================================================
# PDF REPORT GENERATION
# ==================================================

def generate_pdf_report(
    input_values,
    predicted_label,
    potable_probability,
    non_potable_probability,
    threshold
):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "AquaTitle",
        parent=styles["Title"],
        fontSize=24,
        textColor=colors.HexColor("#0B4560"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "AquaSubtitle",
        parent=styles["Normal"],
        fontSize=11,
        textColor=colors.HexColor("#087F83"),
        alignment=TA_CENTER,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "AquaHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#0B4560"),
        spaceBefore=14,
        spaceAfter=9
    )

    normal_style = ParagraphStyle(
        "AquaNormal",
        parent=styles["Normal"],
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#244B5D")
    )

    elements = []

    elements.append(
        Paragraph("AquaSense", title_style)
    )

    elements.append(
        Paragraph(
            "AI-Powered Water Quality Prediction Report",
            subtitle_style
        )
    )

    elements.append(
        Paragraph(
            f"<b>Report Generated:</b> "
            f"{datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            normal_style
        )
    )

    elements.append(
        Paragraph(
            "Water Quality Parameters",
            heading_style
        )
    )

    parameter_data = [
        ["Parameter", "Measured Value"]
    ]

    for feature in features:

        parameter_data.append([
            feature.replace("_", " "),
            f"{input_values[feature]:,.2f}"
        ])

    parameter_table = Table(
        parameter_data,
        colWidths=[3.5 * inch, 2.5 * inch]
    )

    parameter_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#0B5672")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, 1), (-1, -1),
         colors.HexColor("#EAF6F5")),
        ("TEXTCOLOR", (0, 1), (-1, -1),
         colors.HexColor("#173F52")),
        ("GRID", (0, 0), (-1, -1), 0.5,
         colors.HexColor("#A8D5D1")),
        ("PADDING", (0, 0), (-1, -1), 9),
    ]))

    elements.append(parameter_table)

    elements.append(
        Paragraph(
            "Prediction Results",
            heading_style
        )
    )

    result_data = [
        ["Result", "Value"],
        ["Predicted Class", predicted_label],
        ["Classification Threshold", f"{threshold:.2f}"],
        ["Potable Probability",
         f"{potable_probability * 100:.2f}%"],
        ["Not Potable Probability",
         f"{non_potable_probability * 100:.2f}%"]
    ]

    result_table = Table(
        result_data,
        colWidths=[3.5 * inch, 2.5 * inch]
    )

    result_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#087F83")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, 1), (-1, -1),
         colors.HexColor("#F0F8F7")),
        ("TEXTCOLOR", (0, 1), (-1, -1),
         colors.HexColor("#173F52")),
        ("GRID", (0, 0), (-1, -1), 0.5,
         colors.HexColor("#A8D5D1")),
        ("PADDING", (0, 0), (-1, -1), 9),
    ]))

    elements.append(result_table)

    elements.append(
        Paragraph(
            "Important Safety Disclaimer",
            heading_style
        )
    )

    elements.append(
        Paragraph(
            "These percentages represent the model's estimated "
            "class probabilities, not certified measurements of "
            "drinking-water safety. Laboratory testing is required "
            "to establish whether water is safe for consumption. "
            "AquaSense is an educational and ML-based screening tool "
            "and must not replace professional water-quality testing.",
            normal_style
        )
    )

    elements.append(Spacer(1, 25))

    elements.append(
        Paragraph(
            "Generated by AquaSense | Python, Scikit-learn and Streamlit",
            ParagraphStyle(
                "Footer",
                parent=normal_style,
                alignment=TA_CENTER,
                textColor=colors.HexColor("#087F83")
            )
        )
    )

    doc.build(elements)

    buffer.seek(0)

    return buffer.getvalue()


# ==================================================
# PREDICTION
# ==================================================

if submitted:

    try:

        input_df = pd.DataFrame(
            [[input_values[feature] for feature in features]],
            columns=features
        )

        probabilities = model.predict_proba(input_df)[0]

            # Match probabilities to their actual class labels
        class_probabilities = dict(zip(model.classes_, probabilities))

        potable_probability = float(class_probabilities[1])
        non_potable_probability = float(class_probabilities[0])

        prediction = int(
         potable_probability >= threshold
        )

        predicted_label = class_mapping[prediction]

        # Scroll target

        st.markdown(
            '<div id="prediction-results"></div>',
            unsafe_allow_html=True
        )

        components.html(
            """
            <script>
                window.parent.document
                    .getElementById("prediction-results")
                    ?.scrollIntoView({
                        behavior: "smooth",
                        block: "start"
                    });
            </script>
            """,
            height=0
        )

        st.markdown("---")
        st.markdown("## Prediction Results")

        # Prediction output

        if prediction == 1:

            st.markdown(
                """
                <div class="prediction-banner">
                    <p class="prediction-result">
                        Prediction: POTABLE
                    </p>
                    <p class="prediction-description">
                        The model classifies this sample as
                        <b>Potable</b> based on the entered parameters.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

        else:

            st.markdown(
                """
                <div class="prediction-banner">
                    <p class="prediction-result">
                        Prediction: NOT POTABLE
                    </p>
                    <p class="prediction-description">
                        The model classifies this sample as
                        <b>Not Potable</b> based on the entered parameters.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

        # Probability display

        result_col1, result_col2 = st.columns(2)

        with result_col1:

            st.metric(
                "Not Potable",
                f"{non_potable_probability * 100:.2f}%"
            )

            st.progress(non_potable_probability)

        with result_col2:

            st.metric(
                "Potable",
                f"{potable_probability * 100:.2f}%"
            )

            st.progress(potable_probability)

        st.markdown("---")

        # Prediction details

        st.markdown("### Prediction Details")

        result_df = pd.DataFrame({
            "Parameter": [
                "Predicted Class",
                "Classification Threshold",
                "Potable Probability",
                "Not Potable Probability"
            ],
            "Value": [
                predicted_label,
                f"{threshold:.2f}",
                f"{potable_probability * 100:.2f}%",
                f"{non_potable_probability * 100:.2f}%"
            ]
        })

        st.table(result_df)

        # Generate PDF report

        pdf_report = generate_pdf_report(
            input_values=input_values,
            predicted_label=predicted_label,
            potable_probability=potable_probability,
            non_potable_probability=non_potable_probability,
            threshold=threshold
        )

        # Save successful prediction

        save_prediction(
            input_df=input_df,
            predicted_label=predicted_label,
            potable_probability=potable_probability,
            non_potable_probability=non_potable_probability,
            threshold=threshold
        )

        # Important disclaimer

        st.markdown(
            """
            <div class="important-note">
                <b>Important:</b> These percentages represent
                the model's estimated class probabilities,
                not certified measurements of drinking-water
                safety. Laboratory testing is required to
                establish whether water is safe for consumption.
            </div>
            """,
            unsafe_allow_html=True
        )

        # PDF download button

        left_col, download_col, right_col = st.columns([1, 2, 1])

        with download_col:

            st.download_button(
                label="📄 Download PDF Report",
                data=pdf_report,
                file_name="AquaSense_Water_Quality_Report.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="aquasense_pdf_download"
            )

    except Exception as e:

        st.error(
            f"Prediction could not be completed: {e}"
        )


# ==================================================
# PREDICTION HISTORY
# ==================================================

st.markdown("---")
st.markdown("## 📋 Prediction History")

st.write(
    "View, download and manage your previously recorded "
    "water quality predictions."
)

history = get_prediction_history()

if not history.empty:

    # Summary metrics

    total = len(history)

    potable_count = (
        history["predicted_label"] == "Potable"
    ).sum()

    not_potable_count = (
        history["predicted_label"] == "Not Potable"
    ).sum()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Predictions", total)

    with col2:
        st.metric("Potable Predictions", int(potable_count))

    with col3:
        st.metric("Not Potable Predictions", int(not_potable_count))

    st.markdown("### Recent Predictions")

    display_history = history[[
        "timestamp",
        "predicted_label",
        "potable_probability",
        "non_potable_probability"
    ]].copy()

    display_history["potable_probability"] = (
        display_history["potable_probability"] * 100
    ).round(2).astype(str) + "%"

    display_history["non_potable_probability"] = (
        display_history["non_potable_probability"] * 100
    ).round(2).astype(str) + "%"

    display_history.columns = [
        "Date & Time",
        "Prediction",
        "Potable Probability",
        "Not Potable Probability"
    ]

    st.dataframe(
        display_history,
        use_container_width=True,
        hide_index=True
    )

    
    # Export and Clear History buttons
csv_data = history.to_csv(index=False).encode("utf-8")

export_col, clear_col = st.columns(
    [1, 1],
    vertical_alignment="center"
)

with export_col:
    st.download_button(
        label="📥 Export Prediction History (CSV)",
        data=csv_data,
        file_name="AquaSense_Prediction_History.csv",
        mime="text/csv",
        use_container_width=True,
        key="aquasense_history_csv"
    )

with clear_col:
    if st.button(
        "🗑️ Clear Prediction History",
        use_container_width=True,
        key="clear_history_button"
    ):
        clear_prediction_history()
        st.success("Prediction history cleared!")
        st.rerun()

# ==================================================
# MODEL INFORMATION
# ALWAYS DISPLAYED
# ==================================================

st.markdown("---")
st.markdown("## Model Information")

info_col1, info_col2 = st.columns(2)

with info_col1:

    st.markdown(
        """
        <div class="model-info-card">
            <div class="model-info-item">
                <b>Algorithm:</b> Random Forest
            </div>
            <div class="model-info-item">
                <b>Imputation:</b> Median
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

with info_col2:

    st.markdown(
        f"""
        <div class="model-info-card">
            <div class="model-info-item">
                <b>Threshold:</b> {threshold:.2f}
            </div>
            <div class="model-info-item">
                <b>Features:</b> {len(features)}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==================================================
# ABOUT AQUASENSE
# ==================================================

st.markdown("---")
st.markdown("## About AquaSense")

st.markdown(
    """
    <div class="about-section">
        AquaSense is an AI-powered water quality prediction
        application that analyzes water characteristics and
        predicts whether a water sample is potable or non-potable.
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown("### Machine Learning Model")

st.write(
    "The system uses a tuned Random Forest Classifier. "
    "Median imputation is incorporated into the model "
    "pipeline to handle missing feature values."
)

st.markdown("### Input Parameters")

feature_descriptions = {
    "ph": "Acidity or alkalinity of water",
    "Hardness": "Concentration of dissolved calcium and magnesium",
    "Solids": "Total dissolved solids",
    "Chloramines": "Chloramine concentration",
    "Sulfate": "Sulfate concentration",
    "Conductivity": "Electrical conductivity",
    "Organic_carbon": "Organic carbon concentration",
    "Trihalomethanes": "Trihalomethane concentration",
    "Turbidity": "Cloudiness of water"
}

for feature in features:

    st.write(
        f"**{feature}:** "
        f"{feature_descriptions.get(feature, 'Water quality parameter')}"
    )

st.markdown(
    """
    <div class="important-note">
        AquaSense is an ML-based screening and educational
        tool. Its predictions are not a substitute for
        laboratory water-quality testing.
    </div>
    """,
    unsafe_allow_html=True
)


# ==================================================
# FOOTER
# ==================================================

st.markdown("---")

st.markdown(
    """
    <div class="footer">
        AquaSense | AI-Powered Water Quality Prediction<br>
        Developed using Python, Scikit-learn and Streamlit
    </div>
    """,
    unsafe_allow_html=True
)

