import re
import sqlite3
from datetime import date, datetime
from typing import Optional

import pandas as pd
import streamlit as st


DB_NAME = "patients.db"


def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def create_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            date_of_birth TEXT NOT NULL,
            email TEXT NOT NULL,
            glucose REAL NOT NULL,
            haemoglobin REAL NOT NULL,
            cholesterol REAL NOT NULL,
            remarks TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def insert_patient(full_name, dob, email, glucose, haemoglobin, cholesterol, remarks):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO patients
        (full_name, date_of_birth, email, glucose, haemoglobin, cholesterol, remarks, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            full_name,
            str(dob),
            email,
            float(glucose),
            float(haemoglobin),
            float(cholesterol),
            remarks,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )
    conn.commit()
    conn.close()


def fetch_patients():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM patients ORDER BY id DESC", conn)
    conn.close()
    return df


def update_patient(record_id, full_name, dob, email, glucose, haemoglobin, cholesterol, remarks):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE patients
        SET full_name=?, date_of_birth=?, email=?, glucose=?, haemoglobin=?, cholesterol=?, remarks=?
        WHERE id=?
        """,
        (
            full_name,
            str(dob),
            email,
            float(glucose),
            float(haemoglobin),
            float(cholesterol),
            remarks,
            int(record_id),
        ),
    )
    conn.commit()
    conn.close()


def delete_patient(record_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM patients WHERE id=?", (int(record_id),))
    conn.commit()
    conn.close()


def is_valid_email(email: str) -> bool:
    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    return re.match(pattern, email) is not None


def validate_inputs(full_name, dob, email, glucose, haemoglobin, cholesterol) -> Optional[str]:
    if not full_name.strip():
        return "Full Name is required."

    if dob > date.today():
        return "Date of Birth cannot be a future date."

    if not is_valid_email(email):
        return "Please enter a valid email address."

    try:
        glucose = float(glucose)
        haemoglobin = float(haemoglobin)
        cholesterol = float(cholesterol)
    except ValueError:
        return "Glucose, Haemoglobin and Cholesterol must be numeric values."

    if glucose <= 0 or haemoglobin <= 0 or cholesterol <= 0:
        return "Blood test values must be greater than 0."

    return None


def predict_health_risk(glucose, haemoglobin, cholesterol):
    """
    Basic AI/ML-style health-risk prediction logic.
    This function can later be replaced with a trained model or external Health API.
    """
    glucose = float(glucose)
    haemoglobin = float(haemoglobin)
    cholesterol = float(cholesterol)

    risks = []

    if glucose >= 126:
        risks.append("High diabetes risk")
    elif glucose >= 100:
        risks.append("Prediabetes risk")

    if haemoglobin < 12:
        risks.append("Possible anaemia risk")
    elif haemoglobin > 17:
        risks.append("High haemoglobin level")

    if cholesterol >= 240:
        risks.append("High cholesterol risk")
    elif cholesterol >= 200:
        risks.append("Borderline cholesterol risk")

    if not risks:
        return "Low Risk: Blood test values are within acceptable range."

    return " | ".join(risks)


def main():
    st.set_page_config(
        page_title="Health Prediction Application",
        page_icon="🩺",
        layout="wide",
    )

    create_table()

    st.title("🩺 Health Prediction Application")
    st.caption("Junior AI/ML Developer Task 1 - Python, Streamlit, SQLite, Health Risk Prediction")

    menu = st.sidebar.radio(
        "Navigation",
        ["Add Patient", "View Records", "Update Record", "Delete Record"],
    )

    if menu == "Add Patient":
        st.subheader("Add New Patient Record")

        with st.form("add_patient_form"):
            col1, col2 = st.columns(2)

            with col1:
                full_name = st.text_input("Full Name")
                dob = st.date_input("Date of Birth", min_value=date(1900, 1, 1), max_value=date.today())
                email = st.text_input("Email Address")

            with col2:
                glucose = st.number_input("Glucose (mg/dL)", min_value=0.0, step=1.0)
                haemoglobin = st.number_input("Haemoglobin (g/dL)", min_value=0.0, step=0.1)
                cholesterol = st.number_input("Cholesterol (mg/dL)", min_value=0.0, step=1.0)

            submitted = st.form_submit_button("Generate Prediction and Save")

            if submitted:
                error = validate_inputs(full_name, dob, email, glucose, haemoglobin, cholesterol)
                if error:
                    st.error(error)
                else:
                    remarks = predict_health_risk(glucose, haemoglobin, cholesterol)
                    insert_patient(full_name, dob, email, glucose, haemoglobin, cholesterol, remarks)
                    st.success("Patient record saved successfully.")
                    st.info(f"AI/ML Prediction Remarks: {remarks}")

    elif menu == "View Records":
        st.subheader("Patient Records")
        df = fetch_patients()

        if df.empty:
            st.warning("No records found.")
        else:
            st.dataframe(df, use_container_width=True)
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Download Records as CSV",
                data=csv,
                file_name="patient_records.csv",
                mime="text/csv",
            )

    elif menu == "Update Record":
        st.subheader("Update Existing Patient Record")
        df = fetch_patients()

        if df.empty:
            st.warning("No records available to update.")
        else:
            record_id = st.selectbox("Select Record ID", df["id"].tolist())
            selected = df[df["id"] == record_id].iloc[0]

            with st.form("update_patient_form"):
                col1, col2 = st.columns(2)

                with col1:
                    full_name = st.text_input("Full Name", selected["full_name"])
                    dob = st.date_input(
                        "Date of Birth",
                        value=datetime.strptime(selected["date_of_birth"], "%Y-%m-%d").date(),
                        min_value=date(1900, 1, 1),
                        max_value=date.today(),
                    )
                    email = st.text_input("Email Address", selected["email"])

                with col2:
                    glucose = st.number_input("Glucose (mg/dL)", value=float(selected["glucose"]), min_value=0.0, step=1.0)
                    haemoglobin = st.number_input("Haemoglobin (g/dL)", value=float(selected["haemoglobin"]), min_value=0.0, step=0.1)
                    cholesterol = st.number_input("Cholesterol (mg/dL)", value=float(selected["cholesterol"]), min_value=0.0, step=1.0)

                submitted = st.form_submit_button("Update Record")

                if submitted:
                    error = validate_inputs(full_name, dob, email, glucose, haemoglobin, cholesterol)
                    if error:
                        st.error(error)
                    else:
                        remarks = predict_health_risk(glucose, haemoglobin, cholesterol)
                        update_patient(record_id, full_name, dob, email, glucose, haemoglobin, cholesterol, remarks)
                        st.success("Patient record updated successfully.")
                        st.info(f"Updated AI/ML Prediction Remarks: {remarks}")

    elif menu == "Delete Record":
        st.subheader("Delete Patient Record")
        df = fetch_patients()

        if df.empty:
            st.warning("No records available to delete.")
        else:
            record_id = st.selectbox("Select Record ID to Delete", df["id"].tolist())
            selected = df[df["id"] == record_id].iloc[0]

            st.write("Selected Record:")
            st.json(selected.to_dict())

            if st.button("Delete Record"):
                delete_patient(record_id)
                st.success("Patient record deleted successfully.")


if __name__ == "__main__":
    main()
