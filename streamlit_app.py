import streamlit as st
import pandas as pd
from snowflake.snowpark import Session

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
# -----------------------------
# Snowflake Connection
# -----------------------------
connection_parameters = {
    "account": os.getenv("account"),
    "user": os.getenv("user"),
    "password": os.getenv("password"),
    "role": os.getenv("role"),
    "warehouse": os.getenv("warehouse"),
    "database": os.getenv("database"),
    "schema": os.getenv("schema")
}


session = Session.builder.configs(connection_parameters).create()

st.title("🔐 Snowflake Security Lab")

# -----------------------------
# Role Dropdown
# -----------------------------
role = st.selectbox(
    "Select Role",
    ["HR_ROLE", "FINANCE_ROLE", "ANALYST_ROLE"]
)

# Switch role dynamically
try:
    session.sql(f"USE ROLE {role}").collect()
except Exception as e:
    print("Received error while switching the role")
    print(str(e))

# -----------------------------
# Show Applied Policies
# -----------------------------
st.subheader("Applied Masking Policies")

policy_query = """
SELECT
    "POLICY_NAME",
    "REF_COLUMN_NAME",
    "POLICY_KIND",
    "POLICY_DB",
    "POLICY_SCHEMA",
    "POLICY_STATUS"
FROM
    TABLE(INFORMATION_SCHEMA.POLICY_REFERENCES(
        REF_ENTITY_NAME => 'SECURITY_LAB_DB.hr_schema.EMPLOYEE',
        REF_ENTITY_DOMAIN => 'TABLE'
    ));
"""

try:
    policies = session.sql(policy_query).to_pandas()
    st.dataframe(policies)
except Exception as e:
    print("Received error while retrieving role policies")
    print(str(e))

# -----------------------------
# Show Employee Data
# -----------------------------
st.subheader("Employee Data")

try:
    result = session.sql("SELECT * FROM Employee")
    df = result.to_pandas()
except Exception as e:
    print("Received error while retrieving Employees details")
    print(str(e))
    df = pd.DataFrame()

st.dataframe(df)