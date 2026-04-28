import streamlit as st
from streamlit_option_menu import option_menu
from auth import hash_password
from database import *
from models import *
from pdf_generator import generate_pdf
from analytics import generate_charts
import pandas as pd

st.set_page_config(page_title="AI Health Assistant", layout="wide")

# ================= HELPER FUNCTION =================
def load_data_from_file(uploaded_file, expected_columns):
    """Parse uploaded CSV/Excel file and return values as a dictionary."""
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(uploaded_file)
        else:
            st.error("Please upload a CSV or Excel file")
            return None
        
        # Take first row of data
        if len(df) > 0:
            row = df.iloc[0].to_dict()
            # Match column names (case-insensitive)
            result = {}
            df_columns_lower = {col.lower(): col for col in row.keys()}
            
            for expected_col in expected_columns:
                if expected_col.lower() in df_columns_lower:
                    actual_col = df_columns_lower[expected_col.lower()]
                    result[expected_col] = row[actual_col]
            
            return result
        else:
            st.error("File is empty")
            return None
            
    except Exception as e:
        st.error(f"Error reading file: {e}")
        return None


# SESSION
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# Initialize session state for form values
if "diabetes_values" not in st.session_state:
    st.session_state.diabetes_values = {}
if "heart_values" not in st.session_state:
    st.session_state.heart_values = {}
if "parkinsons_values" not in st.session_state:
    st.session_state.parkinsons_values = {}

# LOGIN PAGE
if not st.session_state.logged_in:

    st.title("🩺 AI Health Assistant")

    choice = st.radio("Select Option", ["Login", "Register"])

    if choice == "Login":
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if check_user(username, hash_password(password)):
                st.session_state.logged_in = True
                st.session_state.username = username
                st.rerun()
            else:
                st.error("Invalid Credentials")

    else:
        username = st.text_input("Create Username")
        password = st.text_input("Create Password", type="password")

        if st.button("Register"):
            if add_user(username, hash_password(password)):
                st.success("Account Created")
            else:
                st.error("Username exists")

# DASHBOARD
else:

    st.sidebar.success(f"Logged in as {st.session_state.username}")

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    menu = ["Diabetes", "Heart Disease", "Parkinson's", "History", "Analytics"]
    selected = option_menu("Menu", menu)

    # ================= DIABETES =================
    if selected == "Diabetes":

        st.subheader("🩸 Diabetes Prediction")
        
        # File Upload Section
        st.markdown("#### 📁 Upload Patient Data (Optional)")
        diabetes_columns = ["Pregnancies", "Glucose", "BloodPressure", "SkinThickness", 
                          "Insulin", "BMI", "DiabetesPedigreeFunction", "Age"]
        
        uploaded_file = st.file_uploader(
            "Upload CSV or Excel file", 
            type=['csv', 'xlsx', 'xls'],
            key="diabetes_upload",
            help=f"Expected columns: {', '.join(diabetes_columns)}"
        )
        
        if uploaded_file:
            loaded_data = load_data_from_file(uploaded_file, diabetes_columns)
            if loaded_data:
                st.session_state.diabetes_values = loaded_data
                st.success("✅ Data loaded successfully!")
        
        # Download template button
        template_df = pd.DataFrame(columns=diabetes_columns)
        template_csv = template_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Template",
            data=template_csv,
            file_name="diabetes_template.csv",
            mime="text/csv"
        )
        
        st.markdown("---")

        col1, col2, col3 = st.columns(3)
        
        # Get values from session state or use defaults
        dv = st.session_state.diabetes_values

        with col1:
            Pregnancies = st.number_input("Pregnancies", 0, 20, 
                                         int(dv.get("Pregnancies", 0)))
            Glucose = st.number_input("Glucose", 0, 300, 
                                     int(dv.get("Glucose", 120)))
            BP = st.number_input("Blood Pressure", 0, 200, 
                                int(dv.get("BloodPressure", 70)))

        with col2:
            Skin = st.number_input("Skin Thickness", 0, 100, 
                                  int(dv.get("SkinThickness", 20)))
            Insulin = st.number_input("Insulin", 0, 900, 
                                     int(dv.get("Insulin", 80)))
            BMI = st.number_input("BMI", 0.0, 70.0, 
                                 float(dv.get("BMI", 25.0)))

        with col3:
            DPF = st.number_input("DPF", 0.0, 2.5, 
                                 float(dv.get("DiabetesPedigreeFunction", 0.5)))
            Age = st.number_input("Age", 1, 120, 
                                 int(dv.get("Age", 30)))

        if st.button("Predict", key="dia_btn"):
            data = [Pregnancies, Glucose, BP, Skin, Insulin, BMI, DPF, Age]

            prob = diabetes_model.predict_proba([data])[0][1]
            risk = round(prob * 100, 2)

            if risk > 50:
                st.error("⚠️ High Risk of Diabetes")
            else:
                st.success("✅ Low Risk of Diabetes")

            st.write(f"Risk: {risk}%")

    # ================= HEART =================
    elif selected == "Heart Disease":

        st.subheader("❤️ Heart Disease Prediction")
        
        # File Upload Section
        st.markdown("#### 📁 Upload Patient Data (Optional)")
        heart_columns = ["age", "sex", "cp", "trestbps", "chol", "fbs", 
                        "thalach", "exang", "oldpeak"]
        
        uploaded_file = st.file_uploader(
            "Upload CSV or Excel file", 
            type=['csv', 'xlsx', 'xls'],
            key="heart_upload",
            help=f"Expected columns: {', '.join(heart_columns)}"
        )
        
        if uploaded_file:
            loaded_data = load_data_from_file(uploaded_file, heart_columns)
            if loaded_data:
                st.session_state.heart_values = loaded_data
                st.success("✅ Data loaded successfully!")
        
        # Download template
        template_df = pd.DataFrame(columns=heart_columns)
        template_csv = template_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Template",
            data=template_csv,
            file_name="heart_template.csv",
            mime="text/csv"
        )
        
        st.markdown("---")

        col1, col2, col3 = st.columns(3)
        
        hv = st.session_state.heart_values

        with col1:
            age = st.number_input("Age", 1, 120, int(hv.get("age", 45)))
            sex = st.selectbox("Sex", [0, 1], index=int(hv.get("sex", 0)))
            cp = st.selectbox("Chest Pain Type", [0, 1, 2, 3], 
                             index=int(hv.get("cp", 0)))

        with col2:
            trestbps = st.number_input("Resting BP", 80, 200, 
                                       int(hv.get("trestbps", 120)))
            chol = st.number_input("Cholesterol", 100, 600, 
                                   int(hv.get("chol", 200)))
            fbs = st.selectbox("Fasting Blood Sugar", [0, 1], 
                              index=int(hv.get("fbs", 0)))

        with col3:
            thalach = st.number_input("Max Heart Rate", 60, 220, 
                                      int(hv.get("thalach", 150)))
            exang = st.selectbox("Exercise Angina", [0, 1], 
                                index=int(hv.get("exang", 0)))
            oldpeak = st.number_input("Oldpeak", 0.0, 6.0, 
                                      float(hv.get("oldpeak", 1.0)))

        if st.button("Predict", key="heart_btn"):
            data = [age, sex, cp, trestbps, chol, fbs, 1, thalach, exang, oldpeak, 1, 0, 1]

            result = heart_model.predict([data])[0]

            if result == 1:
                st.error("⚠️ Heart Disease Risk")
            else:
                st.success("✅ Healthy")

    # ================= PARKINSON =================
    elif selected == "Parkinson's":

        st.subheader("🧠 Parkinson's Prediction")
        
        # File Upload Section
        st.markdown("#### 📁 Upload Patient Data (Optional)")
        parkinsons_columns = [
            "MDVP:Fo(Hz)", "MDVP:Fhi(Hz)", "MDVP:Flo(Hz)", "MDVP:Jitter(%)",
            "MDVP:Jitter(Abs)", "MDVP:RAP", "MDVP:PPQ", "Jitter:DDP",
            "MDVP:Shimmer", "MDVP:Shimmer(dB)", "Shimmer:APQ3", "Shimmer:APQ5",
            "MDVP:APQ", "Shimmer:DDA", "NHR", "HNR", "RPDE", "DFA",
            "spread1", "spread2", "D2", "PPE"
        ]
        
        uploaded_file = st.file_uploader(
            "Upload CSV or Excel file", 
            type=['csv', 'xlsx', 'xls'],
            key="parkinsons_upload",
            help="Upload a file with Parkinson's voice measurement data"
        )
        
        if uploaded_file:
            loaded_data = load_data_from_file(uploaded_file, parkinsons_columns)
            if loaded_data:
                st.session_state.parkinsons_values = loaded_data
                st.success("✅ Data loaded successfully!")
        
        # Download template
        template_df = pd.DataFrame(columns=parkinsons_columns)
        template_csv = template_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Template",
            data=template_csv,
            file_name="parkinsons_template.csv",
            mime="text/csv"
        )
        
        st.markdown("---")

        col1, col2, col3 = st.columns(3)
        
        pv = st.session_state.parkinsons_values

        with col1:
            fo = st.number_input("MDVP:Fo(Hz)", 50.0, 300.0, 
                                float(pv.get("MDVP:Fo(Hz)", 120.0)))
            fhi = st.number_input("MDVP:Fhi(Hz)", 50.0, 300.0, 
                                 float(pv.get("MDVP:Fhi(Hz)", 150.0)))
            flo = st.number_input("MDVP:Flo(Hz)", 50.0, 300.0, 
                                 float(pv.get("MDVP:Flo(Hz)", 100.0)))
            jitter_percent = st.number_input("Jitter (%)", 0.0, 1.0, 
                                            float(pv.get("MDVP:Jitter(%)", 0.01)))
            jitter_abs = st.number_input("Jitter (Abs)", 0.0, 1.0, 
                                        float(pv.get("MDVP:Jitter(Abs)", 0.0001)))
            rap = st.number_input("RAP", 0.0, 1.0, 
                                 float(pv.get("MDVP:RAP", 0.01)))
            ppq = st.number_input("PPQ", 0.0, 1.0, 
                                 float(pv.get("MDVP:PPQ", 0.01)))

        with col2:
            ddp = st.number_input("DDP", 0.0, 1.0, 
                                 float(pv.get("Jitter:DDP", 0.01)))
            shimmer = st.number_input("Shimmer", 0.0, 1.0, 
                                     float(pv.get("MDVP:Shimmer", 0.03)))
            shimmer_db = st.number_input("Shimmer (dB)", 0.0, 1.0, 
                                        float(pv.get("MDVP:Shimmer(dB)", 0.3)))
            apq3 = st.number_input("APQ3", 0.0, 1.0, 
                                  float(pv.get("Shimmer:APQ3", 0.02)))
            apq5 = st.number_input("APQ5", 0.0, 1.0, 
                                  float(pv.get("Shimmer:APQ5", 0.03)))
            apq = st.number_input("APQ", 0.0, 1.0, 
                                 float(pv.get("MDVP:APQ", 0.04)))
            dda = st.number_input("DDA", 0.0, 1.0, 
                                 float(pv.get("Shimmer:DDA", 0.02)))

        with col3:
            nhr = st.number_input("NHR", 0.0, 1.0, 
                                 float(pv.get("NHR", 0.02)))
            hnr = st.number_input("HNR", 0.0, 40.0, 
                                 float(pv.get("HNR", 20.0)))
            rpde = st.number_input("RPDE", 0.0, 1.0, 
                                  float(pv.get("RPDE", 0.5)))
            dfa = st.number_input("DFA", 0.0, 1.0, 
                                 float(pv.get("DFA", 0.7)))
            spread1 = st.number_input("Spread1", -10.0, 0.0, 
                                     float(pv.get("spread1", -5.0)))
            spread2 = st.number_input("Spread2", 0.0, 1.0, 
                                     float(pv.get("spread2", 0.2)))
            d2 = st.number_input("D2", 0.0, 5.0, 
                                float(pv.get("D2", 2.0)))
            ppe = st.number_input("PPE", 0.0, 1.0, 
                                 float(pv.get("PPE", 0.2)))

        if st.button("Predict", key="park_btn"):
            data = [
                fo, fhi, flo, jitter_percent, jitter_abs, rap, ppq,
                ddp, shimmer, shimmer_db, apq3, apq5, apq, dda,
                nhr, hnr, rpde, dfa, spread1, spread2, d2, ppe
            ]

            result = parkinsons_model.predict([data])[0]

            if result == 1:
                st.error("⚠️ Parkinson Detected")
            else:
                st.success("✅ Healthy")

    # ================= HISTORY =================
    elif selected == "History":
        data = get_user_history(st.session_state.username)
        df = pd.DataFrame(data, columns=["Username", "Disease", "Result", "Risk", "Date"])
        st.dataframe(df)

    # ================= ANALYTICS =================
    elif selected == "Analytics":
        history = get_all_history()
        pie, bar = generate_charts(history)
        st.plotly_chart(pie)
        st.plotly_chart(bar)
