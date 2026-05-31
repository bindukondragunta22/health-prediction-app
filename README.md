# Health Prediction Application - Junior AI/ML Developer Task 1

## Project Overview
This is a basic health prediction application developed for the Junior AI/ML Developer Task 1.

The application collects patient blood test details and generates AI/ML-based health risk remarks. It supports CRUD operations, input validation, and persistent storage using SQLite.

## Features
- Create patient records
- Read/view all patient records
- Update existing patient records
- Delete patient records
- Validate email format
- Validate date of birth
- Validate numeric blood test values
- Store records using SQLite database
- Generate health prediction remarks based on glucose, haemoglobin, and cholesterol values
- Download records as CSV

## Technology Stack
- Python
- Streamlit
- SQLite
- Pandas

## Patient Fields
- Full Name
- Date of Birth
- Email Address
- Glucose
- Haemoglobin
- Cholesterol
- Remarks generated from AI/ML prediction logic

## How to Run the Project

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the application
```bash
streamlit run app.py
```

## AI/ML Prediction Logic
The prediction module uses simple health-risk prediction logic based on common blood-test ranges.

Example:
- High glucose indicates possible diabetes risk
- Low haemoglobin indicates possible anaemia risk
- High cholesterol indicates cholesterol-related risk

This module is inside the `predict_health_risk()` function and can later be replaced with an external AI/ML API or trained ML model.

## Demo Video Points
Explain:
1. Why Streamlit was chosen: easy Python-based UI and fast development.
2. Why SQLite was chosen: lightweight persistent storage.
3. How CRUD operations work.
4. How validation is handled.
5. How prediction remarks are generated.
6. Challenges faced: validation, database updates, and risk mapping logic.

## Author
Bindhu Kondragunta
