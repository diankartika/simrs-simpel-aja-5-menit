import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import io

# Configuration
st.set_page_config(
    page_title="SIMRS - Hospital Information Management System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        padding: 0rem 0rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 0.5rem;
        text-align: center;
    }
    .header-title {
        color: #1f77b4;
        font-size: 2.5rem;
        font-weight: bold;
        margin-bottom: 1rem;
    }
    .card {
        background-color: white;
        padding: 1.5rem;
        border-radius: 0.5rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    .status-active { color: #28a745; font-weight: bold; }
    .status-pending { color: #ffc107; font-weight: bold; }
    .status-inactive { color: #dc3545; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'patients' not in st.session_state:
    st.session_state.patients = []
if 'medical_cases' not in st.session_state:
    st.session_state.medical_cases = {
        "Case 1": {
            "gender": "Male", "age": 55,
            "chief_complaint": "Chest pain, dyspnea",
            "diagnosis": "Coronary artery disease",
            "snomed_codes": ["413545004"],
            "icd_codes": ["I25.1"],
            "severity": "Severe"
        },
        "Case 2": {
            "gender": "Female", "age": 32,
            "chief_complaint": "Persistent cough, fever",
            "diagnosis": "Pneumonia",
            "snomed_codes": ["233604007"],
            "icd_codes": ["J18.9"],
            "severity": "Moderate"
        },
        "Case 3": {
            "gender": "Male", "age": 45,
            "chief_complaint": "Polyuria, polydipsia",
            "diagnosis": "Diabetes Mellitus Type 2",
            "snomed_codes": ["44054006"],
            "icd_codes": ["E11.9"],
            "severity": "Moderate"
        },
        "Case 4": {
            "gender": "Female", "age": 28,
            "chief_complaint": "Headache, weakness",
            "diagnosis": "Hypertension",
            "snomed_codes": ["38341003"],
            "icd_codes": ["I10"],
            "severity": "Moderate"
        },
        "Case 5": {
            "gender": "Female", "age": 52,
            "chief_complaint": "Joint pain, swelling",
            "diagnosis": "Rheumatoid Arthritis",
            "snomed_codes": ["69896004"],
            "icd_codes": ["M05.9"],
            "severity": "Moderate"
        },
        "Case 26": {
            "gender": "Male", "age": 60,
            "chief_complaint": "Abdominal pain",
            "diagnosis": "Gastric ulcer",
            "snomed_codes": ["105651000119100", "237627000"],
            "icd_codes": ["K25.9"],
            "severity": "Moderate"
        },
        "Case 27": {
            "gender": "Female", "age": 35,
            "chief_complaint": "Back pain",
            "diagnosis": "Lumbar disc herniation",
            "snomed_codes": ["1268721009"],
            "icd_codes": ["M51.2"],
            "severity": "Moderate"
        },
        "Case 28": {
            "gender": "Male", "age": 48,
            "chief_complaint": "Shortness of breath",
            "diagnosis": "Asthma",
            "snomed_codes": ["195050009"],
            "icd_codes": ["J45.9"],
            "severity": "Moderate"
        },
        "Case 29": {
            "gender": "Female", "age": 42,
            "chief_complaint": "Migraine",
            "diagnosis": "Chronic migraines",
            "snomed_codes": ["37796009"],
            "icd_codes": ["G43.9"],
            "severity": "Mild"
        },
        "Case 30": {
            "gender": "Male", "age": 55,
            "chief_complaint": "Vision problems",
            "diagnosis": "Type 2 Diabetes with complications",
            "snomed_codes": ["44054006"],
            "icd_codes": ["E11.9"],
            "severity": "Moderate"
        }
    }
if 'current_user' not in st.session_state:
    st.session_state.current_user = None
if 'role' not in st.session_state:
    st.session_state.role = None

# ============================================================================
# AUTHENTICATION
# ============================================================================
def show_login():
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("<div class='header-title' style='text-align: center;'>🏥 SIMRS System</div>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; font-size: 1.2rem;'>Hospital Information Management System</p>", unsafe_allow_html=True)
        
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        
        username = st.text_input("Username", placeholder="user@hospital.local")
        password = st.text_input("Password", type="password", placeholder="••••••••")
        role = st.selectbox("Role", ["Doctor", "Nurse", "Admin", "Receptionist", "Auditor"])
        
        if st.button("Login", use_container_width=True, type="primary"):
            if username and password:
                st.session_state.current_user = username
                st.session_state.role = role
                st.rerun()
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        st.info("**Demo Credentials:**\n- Username: demo\n- Password: 123456")

# ============================================================================
# PATIENT MANAGEMENT
# ============================================================================
def patient_management():
    st.header("👤 Patient Management")
    
    tab1, tab2, tab3 = st.tabs(["Register Patient", "View Patients", "Patient Details"])
    
    with tab1:
        st.subheader("Register New Patient")
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Full Name")
            dob = st.date_input("Date of Birth")
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            blood_type = st.selectbox("Blood Type", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"])
        
        with col2:
            email = st.text_input("Email")
            phone = st.text_input("Phone Number")
            address = st.text_area("Address")
            insurance = st.text_input("Insurance Provider")
        
        if st.button("Register Patient", type="primary", use_container_width=True):
            if name and email and phone:
                patient = {
                    "id": f"P{datetime.now().strftime('%Y%m%d%H%M%S')}",
                    "name": name,
                    "dob": dob,
                    "gender": gender,
                    "blood_type": blood_type,
                    "email": email,
                    "phone": phone,
                    "address": address,
                    "insurance": insurance,
                    "registration_date": datetime.now()
                }
                st.session_state.patients.append(patient)
                st.success(f"Patient registered: {name}")
            else:
                st.error("Please fill all required fields")
    
    with tab2:
        st.subheader("Registered Patients")
        if st.session_state.patients:
            patients_df = pd.DataFrame(st.session_state.patients)
            patients_df['age'] = patients_df['dob'].apply(lambda x: (datetime.now().date() - x).days // 365)
            display_df = patients_df[['id', 'name', 'gender', 'age', 'blood_type', 'phone']]
            st.dataframe(display_df, use_container_width=True, hide_index=True)
        else:
            st.info("No patients registered yet")
    
    with tab3:
        if st.session_state.patients:
            patient_names = [p["name"] for p in st.session_state.patients]
            selected = st.selectbox("Select Patient", patient_names)
            patient = next(p for p in st.session_state.patients if p["name"] == selected)
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Patient ID", patient["id"])
            with col2:
                age = (datetime.now().date() - patient["dob"]).days // 365
                st.metric("Age", f"{age} years")
            with col3:
                st.metric("Blood Type", patient["blood_type"])
            with col4:
                st.metric("Gender", patient["gender"])
        else:
            st.info("Register a patient first")

# ============================================================================
# CASE MANAGEMENT
# ============================================================================
def case_management():
    st.header("📋 Case Management with SNOMED-CT & ICD-10")
    
    tab1, tab2, tab3 = st.tabs(["Medical Cases", "Case Analysis", "Export Cases"])
    
    with tab1:
        st.subheader("Select and View Cases")
        
        selected_case = st.selectbox("Select Case", list(st.session_state.medical_cases.keys()))
        case = st.session_state.medical_cases[selected_case]
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Gender", case["gender"])
        with col2:
            st.metric("Age", f"{case['age']} years")
        with col3:
            st.metric("Severity", case["severity"])
        with col4:
            status_color = "🟢" if case["severity"] == "Mild" else "🟡" if case["severity"] == "Moderate" else "🔴"
            st.metric("Status", f"{status_color} {case['severity']}")
        
        st.divider()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Clinical Information")
            st.write("**Chief Complaint:**")
            st.write(case["chief_complaint"])
            st.write("\n**Diagnosis:**")
            st.write(case["diagnosis"])
            
            st.subheader("Coding Information")
            st.write("**ICD-10 Code(s):**")
            for code in case["icd_codes"]:
                st.code(code, language="text")
        
        with col2:
            st.subheader("SNOMED-CT Information")
            st.write("**SNOMED-CT Code(s):**")
            for code in case["snomed_codes"]:
                st.code(code, language="text")
            
            # Add new codes
            st.divider()
            st.write("**Add New Code**")
            new_code = st.text_input("SNOMED-CT Code")
            if st.button("Add Code to Case"):
                if new_code:
                    st.success(f"Code {new_code} added!")
    
    with tab2:
        st.subheader("Case Statistics & Analysis")
        
        # Create analysis dataframe
        analysis_data = []
        for case_name, case_data in st.session_state.medical_cases.items():
            analysis_data.append({
                "Case": case_name,
                "Gender": case_data["gender"],
                "Age": case_data["age"],
                "Diagnosis": case_data["diagnosis"],
                "Severity": case_data["severity"],
                "SNOMED Codes": len(case_data["snomed_codes"]),
                "ICD Codes": len(case_data["icd_codes"])
            })
        
        analysis_df = pd.DataFrame(analysis_data)
        st.dataframe(analysis_df, use_container_width=True, hide_index=True)
        
        # Statistics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Cases", len(st.session_state.medical_cases))
        with col2:
            st.metric("Average Age", f"{analysis_df['Age'].mean():.1f} years")
        with col3:
            male_count = len([c for c in st.session_state.medical_cases.values() if c['gender'] == 'Male'])
            st.metric("Male Cases", male_count)
        with col4:
            female_count = len([c for c in st.session_state.medical_cases.values() if c['gender'] == 'Female'])
            st.metric("Female Cases", female_count)
    
    with tab3:
        st.subheader("Export Case Data")
        
        export_format = st.selectbox("Select Format", ["CSV", "Excel", "JSON"])
        
        # Prepare export data
        export_data = []
        for case_name, case_data in st.session_state.medical_cases.items():
            export_data.append({
                "Case": case_name,
                "Gender": case_data["gender"],
                "Age": case_data["age"],
                "Chief Complaint": case_data["chief_complaint"],
                "Diagnosis": case_data["diagnosis"],
                "SNOMED-CT Codes": "; ".join(case_data["snomed_codes"]),
                "ICD-10 Codes": "; ".join(case_data["icd_codes"]),
                "Severity": case_data["severity"]
            })
        
        export_df = pd.DataFrame(export_data)
        
        if export_format == "CSV":
            csv = export_df.to_csv(index=False)
            st.download_button("Download CSV", csv, "cases.csv", "text/csv")
        elif export_format == "Excel":
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                export_df.to_excel(writer, sheet_name='Cases', index=False)
            st.download_button("Download Excel", buffer.getvalue(), "cases.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        elif export_format == "JSON":
            json_str = export_df.to_json(orient='records', indent=2)
            st.download_button("Download JSON", json_str, "cases.json", "application/json")

# ============================================================================
# CODING SYSTEMS
# ============================================================================
def coding_systems():
    st.header("🔬 Medical Coding Systems")
    
    tab1, tab2 = st.tabs(["ICD-10 Database", "SNOMED-CT Database"])
    
    with tab1:
        st.subheader("ICD-10 Medical Classification")
        
        icd_data = {
            "Code": ["I25.1", "J18.9", "E11.9", "I10", "M05.9", "K25.9", "M51.2", "J45.9", "G43.9", "E11.9"],
            "Description": [
                "Atherosclerotic heart disease",
                "Pneumonia, unspecified",
                "Type 2 diabetes mellitus",
                "Essential (primary) hypertension",
                "Other specified rheumatoid arthritis",
                "Gastric ulcer, unspecified",
                "Lumbar disc herniation",
                "Asthma, unspecified",
                "Migraine, unspecified",
                "Type 2 diabetes with complications"
            ],
            "Category": ["Cardiovascular", "Respiratory", "Endocrine", "Cardiovascular", "Musculoskeletal", "Digestive", "Musculoskeletal", "Respiratory", "Neurological", "Endocrine"]
        }
        
        icd_df = pd.DataFrame(icd_data)
        
        search_icd = st.text_input("Search ICD-10 Code or Description")
        if search_icd:
            filtered = icd_df[
                (icd_df['Code'].str.contains(search_icd, case=False)) |
                (icd_df['Description'].str.contains(search_icd, case=False))
            ]
            st.dataframe(filtered, use_container_width=True, hide_index=True)
        else:
            st.dataframe(icd_df, use_container_width=True, hide_index=True)
    
    with tab2:
        st.subheader("SNOMED-CT Terminology")
        
        snomed_data = {
            "SNOMED Code": [
                "413545004", "233604007", "44054006", "38341003", "69896004",
                "105651000119100", "237627000", "1268721009", "195050009", "37796009"
            ],
            "Display": [
                "Coronary artery disease", "Pneumonia", "Diabetes mellitus type 2",
                "Essential hypertension", "Rheumatoid arthritis",
                "Disorder of foot", "Situation with explicit context", "Lumbar disc herniation",
                "Asthma", "Migraine"
            ],
            "Concept Type": [
                "Disorder", "Disorder", "Disorder", "Disorder", "Disorder",
                "Disorder", "Situation", "Disorder", "Disorder", "Disorder"
            ],
            "Status": ["Active", "Active", "Active", "Active", "Active", "Active", "Active", "Active", "Active", "Active"]
        }
        
        snomed_df = pd.DataFrame(snomed_data)
        
        search_snomed = st.text_input("Search SNOMED-CT Code or Description")
        if search_snomed:
            filtered = snomed_df[
                (snomed_df['SNOMED Code'].str.contains(search_snomed)) |
                (snomed_df['Display'].str.contains(search_snomed, case=False))
            ]
            st.dataframe(filtered, use_container_width=True, hide_index=True)
        else:
            st.dataframe(snomed_df, use_container_width=True, hide_index=True)

# ============================================================================
# AUDIT & COMPLIANCE
# ============================================================================
def audit_compliance():
    st.header("🔍 Audit & Compliance")
    
    tab1, tab2 = st.tabs(["Audit Log", "Compliance Report"])
    
    with tab1:
        st.subheader("System Access Log")
        
        audit_data = {
            "Timestamp": pd.date_range(start="2024-01-01", periods=10, freq="D"),
            "User": ["Dr. Smith", "Nurse Johnson", "Dr. Brown", "Receptionist Lee", "Dr. Smith", "Dr. Wilson", "Nurse Davis", "Pharmacist Taylor", "Dr. Anderson", "Nurse Martinez"],
            "Action": ["View Case 1", "Update EMR", "Add Diagnosis", "Register Patient", "View Case 5", "Print Report", "Update Vital Signs", "Dispense Medication", "View Case 10", "Update Records"],
            "Case/Patient ID": ["Case 1", "P123", "Case 3", "P456", "Case 5", "Case 2", "P789", "P123", "Case 10", "P456"],
            "Status": ["Success", "Success", "Success", "Success", "Success", "Success", "Success", "Success", "Success", "Success"]
        }
        
        audit_df = pd.DataFrame(audit_data)
        st.dataframe(audit_df, use_container_width=True, hide_index=True)
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Export Audit Log"):
                csv = audit_df.to_csv(index=False)
                st.download_button("Download CSV", csv, f"audit_{datetime.now().strftime('%Y%m%d')}.csv", "text/csv")
    
    with tab2:
        st.subheader("Compliance Assessment")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Records Audited", 150)
        with col2:
            st.metric("Compliant", 148)
        with col3:
            st.metric("Issues Found", 2)
        with col4:
            st.metric("Compliance Rate", "98.67%")
        
        st.divider()
        
        st.subheader("Issues & Recommendations")
        issues_data = {
            "Issue": ["Missing SNOMED-CT codes", "Incomplete vital signs entry"],
            "Severity": ["Medium", "Low"],
            "Case/Patient": ["Case 7", "P234"],
            "Action": ["Add required codes", "Complete entry"],
            "Status": ["Open", "In Progress"]
        }
        issues_df = pd.DataFrame(issues_data)
        st.dataframe(issues_df, use_container_width=True, hide_index=True)

# ============================================================================
# DASHBOARD
# ============================================================================
def dashboard():
    st.header("📊 Hospital Dashboard")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📋 Total Cases", len(st.session_state.medical_cases))
    with col2:
        st.metric("👥 Registered Patients", len(st.session_state.patients))
    with col3:
        st.metric("🛏️ Hospital Occupancy", "75%")
    with col4:
        st.metric("👨‍⚕️ Staff Online", 24)
    
    st.divider()
    
    tab1, tab2 = st.tabs(["Overview", "Department Statistics"])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Cases by Gender")
            gender_counts = {"Male": 0, "Female": 0, "Other": 0}
            for case in st.session_state.medical_cases.values():
                gender_counts[case["gender"]] += 1
            
            gender_df = pd.DataFrame({
                "Gender": list(gender_counts.keys()),
                "Count": list(gender_counts.values())
            })
            st.bar_chart(gender_df.set_index("Gender"))
        
        with col2:
            st.subheader("Cases by Severity")
            severity_counts = {"Mild": 0, "Moderate": 0, "Severe": 0}
            for case in st.session_state.medical_cases.values():
                severity_counts[case["severity"]] += 1
            
            severity_df = pd.DataFrame({
                "Severity": list(severity_counts.keys()),
                "Count": list(severity_counts.values())
            })
            st.bar_chart(severity_df.set_index("Severity"))
    
    with tab2:
        st.subheader("Case Distribution")
        diagnosis_counts = {}
        for case in st.session_state.medical_cases.values():
            diag = case["diagnosis"]
            diagnosis_counts[diag] = diagnosis_counts.get(diag, 0) + 1
        
        diagnosis_df = pd.DataFrame({
            "Diagnosis": list(diagnosis_counts.keys()),
            "Count": list(diagnosis_counts.values())
        }).sort_values("Count", ascending=False)
        
        st.bar_chart(diagnosis_df.set_index("Diagnosis"))

# ============================================================================
# MAIN APPLICATION
# ============================================================================
def main():
    if st.session_state.current_user is None:
        st.markdown("<div class='header-title' style='text-align: center;'>🏥</div>", unsafe_allow_html=True)
        show_login()
    else:
        # Sidebar
        st.sidebar.markdown("<div class='header-title' style='font-size: 1.5rem;'>🏥 SIMRS</div>", unsafe_allow_html=True)
        st.sidebar.markdown(f"**User:** {st.session_state.current_user}\n**Role:** {st.session_state.role}")
        st.sidebar.divider()
        
        # Role-based menu
        menu_options = {
            "Admin": ["Dashboard", "Patient Management", "Case Management", "Coding Systems", "Audit & Compliance", "Logout"],
            "Doctor": ["Dashboard", "Case Management", "Coding Systems", "Logout"],
            "Nurse": ["Patient Management", "Case Management", "Logout"],
            "Receptionist": ["Patient Management", "Logout"],
            "Auditor": ["Audit & Compliance", "Dashboard", "Logout"]
        }
        
        menu = menu_options.get(st.session_state.role, ["Logout"])
        page = st.sidebar.radio("Navigation", menu, label_visibility="collapsed")
        
        # Route pages
        if page == "Logout":
            st.session_state.current_user = None
            st.session_state.role = None
            st.rerun()
        elif page == "Dashboard":
            dashboard()
        elif page == "Patient Management":
            patient_management()
        elif page == "Case Management":
            case_management()
        elif page == "Coding Systems":
            coding_systems()
        elif page == "Audit & Compliance":
            audit_compliance()

if __name__ == "__main__":
    main()
