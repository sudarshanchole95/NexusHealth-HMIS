# # import uuid
# # import psycopg2
# # import streamlit as st
# # from datetime import datetime
# # import sys
# # import os

# # PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# # sys.path.insert(0, os.path.join(PROJECT_ROOT, "Datainjetion"))

# # from config import DB_CONFIG

# # st.set_page_config(page_title="Patient Registration", layout="wide")

# # st.title("Patient Registration")

# # # ----------------------------
# # # Database Connection
# # # ----------------------------
# # def get_connection():
# #     return psycopg2.connect(
# #         host=DB_CONFIG["host"],
# #         database=DB_CONFIG["database"],
# #         user=DB_CONFIG["user"],
# #         password=DB_CONFIG["password"],
# #         port=DB_CONFIG["port"]
# #     )


# # # ----------------------------
# # # Patient Form
# # # ----------------------------
# # with st.form("patient_form"):

# #     col1, col2, col3 = st.columns(3)

# #     with col1:
# #         birthdate = st.date_input("Birth Date")
# #         deathdate = st.date_input("Death Date", value=None)
# #         ssn = st.text_input("SSN")
# #         drivers = st.text_input("Driver License")
# #         passport = st.text_input("Passport")

# #     with col2:
# #         prefix = st.text_input("Prefix")
# #         first = st.text_input("First Name")
# #         middle = st.text_input("Middle Name")
# #         last = st.text_input("Last Name")
# #         suffix = st.text_input("Suffix")

# #     with col3:
# #         maiden = st.text_input("Maiden Name")
# #         marital = st.selectbox(
# #             "Marital Status",
# #             ["", "S", "M", "D", "W"]
# #         )
# #         race = st.text_input("Race")
# #         ethnicity = st.text_input("Ethnicity")
# #         gender = st.selectbox(
# #             "Gender",
# #             ["", "M", "F"]
# #         )

# #     birthplace = st.text_input("Birth Place")
# #     address = st.text_input("Address")

# #     col4, col5, col6 = st.columns(3)

# #     with col4:
# #         city = st.text_input("City")

# #     with col5:
# #         state = st.text_input("State")

# #     with col6:
# #         county = st.text_input("County")

# #     col7, col8, col9 = st.columns(3)

# #     with col7:
# #         fips = st.text_input("FIPS")

# #     with col8:
# #         zip_code = st.text_input("ZIP")

# #     with col9:
# #         lat = st.text_input("Latitude")

# #     col10, col11, col12 = st.columns(3)

# #     with col10:
# #         lon = st.text_input("Longitude")

# #     with col11:
# #         healthcare_expenses = st.number_input(
# #             "Healthcare Expenses",
# #             min_value=0.0,
# #             value=0.0
# #         )

# #     with col12:
# #         healthcare_coverage = st.number_input(
# #             "Healthcare Coverage",
# #             min_value=0.0,
# #             value=0.0
# #         )

# #     income = st.number_input(
# #         "Income",
# #         min_value=0,
# #         value=0
# #     )

# #     submit = st.form_submit_button("Save Patient")


# # # ----------------------------
# # # Insert into PostgreSQL
# # # ----------------------------
# # if submit:

# #     try:

# #         conn = get_connection()
# #         cursor = conn.cursor()

# #         cursor.execute(
# #             """
# #             INSERT INTO patients
# #             (
# #                 id,
# #                 birthdate,
# #                 deathdate,
# #                 ssn,
# #                 drivers,
# #                 passport,
# #                 prefix,
# #                 first,
# #                 middle,
# #                 last,
# #                 suffix,
# #                 maiden,
# #                 marital,
# #                 race,
# #                 ethnicity,
# #                 gender,
# #                 birthplace,
# #                 address,
# #                 city,
# #                 state,
# #                 county,
# #                 fips,
# #                 zip,
# #                 lat,
# #                 lon,
# #                 healthcare_expenses,
# #                 healthcare_coverage,
# #                 income,
# #                 created_at,
# #                 updated_at
# #             )

# #             VALUES
# #             (
# #                 %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,
# #                 %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,
# #                 %s,%s,%s,%s,%s,%s,%s,%s,%s,%s
# #             )
# #             """,
# #             (
# #                 str(uuid.uuid4()),
# #                 birthdate,
# #                 deathdate,
# #                 ssn,
# #                 drivers,
# #                 passport,
# #                 prefix,
# #                 first,
# #                 middle,
# #                 last,
# #                 suffix,
# #                 maiden,
# #                 marital,
# #                 race,
# #                 ethnicity,
# #                 gender,
# #                 birthplace,
# #                 address,
# #                 city,
# #                 state,
# #                 county,
# #                 fips,
# #                 zip_code,
# #                 lat,
# #                 lon,
# #                 healthcare_expenses,
# #                 healthcare_coverage,
# #                 income,
# #                 datetime.now(),
# #                 datetime.now()
# #             )
# #         )

# #         conn.commit()

# #         st.success("Patient Added Successfully!")

# #     except Exception as e:
# #         st.error(e)

# #     finally:
# #         cursor.close()
# #         conn.close()

# import uuid
# import psycopg2
# import streamlit as st
# from datetime import datetime, date
# import sys
# import os

# PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# sys.path.insert(0, os.path.join(PROJECT_ROOT, "Datainjetion"))

# from config import DB_CONFIG

# st.set_page_config(page_title="Patient Registration", layout="wide")

# st.title("Patient Registration")

# # ----------------------------
# # Database Connection
# # ----------------------------
# def get_connection():
#     return psycopg2.connect(
#         host=DB_CONFIG["host"],
#         database=DB_CONFIG["database"],
#         user=DB_CONFIG["user"],
#         password=DB_CONFIG["password"],
#         port=DB_CONFIG["port"]
#     )


# # ----------------------------
# # Show confirmation for the last saved patient (persists across the rerun
# # that happens automatically when a Streamlit form is submitted)
# # ----------------------------
# if "last_patient" in st.session_state:
#     p = st.session_state["last_patient"]
#     st.success("Patient Added Successfully!")
#     st.info(
#         f"**Patient ID:** {p['id']}\n\n"
#         f"**Name:** {p['first']} {p['middle']} {p['last']}"
#     )


# # ----------------------------
# # Patient Form
# # ----------------------------
# with st.form("patient_form"):

#     col1, col2, col3 = st.columns(3)

#     with col1:
#         birthdate = st.date_input(
#             "Birth Date",
#             value=date(2000, 1, 1),
#             min_value=date(1900, 1, 1),
#             max_value=date.today()
#         )
#         ssn = st.text_input("SSN")
#         drivers = st.text_input("Driver License")
#         passport = st.text_input("Passport")

#     with col2:
#         prefix = st.text_input("Prefix")
#         first = st.text_input("First Name")
#         middle = st.text_input("Middle Name")
#         last = st.text_input("Last Name")
#         suffix = st.text_input("Suffix")

#     with col3:
#         maiden = st.text_input("Maiden Name")
#         marital = st.selectbox(
#             "Marital Status",
#             ["", "S", "M", "D", "W"]
#         )
#         race = st.text_input("Race")
#         ethnicity = st.text_input("Ethnicity")
#         gender = st.selectbox(
#             "Gender",
#             ["", "M", "F"]
#         )

#     birthplace = st.text_input("Birth Place")
#     address = st.text_input("Address")

#     col4, col5, col6 = st.columns(3)

#     with col4:
#         city = st.text_input("City")

#     with col5:
#         state = st.text_input("State")

#     with col6:
#         county = st.text_input("County")

#     col7, col8, col9 = st.columns(3)

#     with col7:
#         fips = st.text_input("FIPS")

#     with col8:
#         zip_code = st.text_input("ZIP")

#     with col9:
#         lat = st.text_input("Latitude")

#     col10, col11, col12 = st.columns(3)

#     with col10:
#         lon = st.text_input("Longitude")

#     with col11:
#         healthcare_expenses = st.number_input(
#             "Healthcare Expenses",
#             min_value=0.0,
#             value=0.0
#         )

#     with col12:
#         healthcare_coverage = st.number_input(
#             "Healthcare Coverage",
#             min_value=0.0,
#             value=0.0
#         )

#     income = st.number_input(
#         "Income",
#         min_value=0,
#         value=0
#     )

#     submit = st.form_submit_button("Save Patient")


# # ----------------------------
# # Insert into PostgreSQL
# # ----------------------------
# if submit:

#     conn = None
#     cursor = None

#     try:

#         new_id = str(uuid.uuid4())

#         conn = get_connection()
#         cursor = conn.cursor()

#         cursor.execute(
#             """
#             INSERT INTO patients
#             (
#                 id,
#                 birthdate,
#                 ssn,
#                 drivers,
#                 passport,
#                 prefix,
#                 first,
#                 middle,
#                 last,
#                 suffix,
#                 maiden,
#                 marital,
#                 race,
#                 ethnicity,
#                 gender,
#                 birthplace,
#                 address,
#                 city,
#                 state,
#                 county,
#                 fips,
#                 zip,
#                 lat,
#                 lon,
#                 healthcare_expenses,
#                 healthcare_coverage,
#                 income,
#                 created_at,
#                 updated_at
#             )

#             VALUES
#             (
#                 %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,
#                 %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,
#                 %s,%s,%s,%s,%s,%s,%s,%s,%s
#             )
#             """,
#             (
#                 new_id,
#                 birthdate,
#                 ssn,
#                 drivers,
#                 passport,
#                 prefix,
#                 first,
#                 middle,
#                 last,
#                 suffix,
#                 maiden,
#                 marital,
#                 race,
#                 ethnicity,
#                 gender,
#                 birthplace,
#                 address,
#                 city,
#                 state,
#                 county,
#                 fips,
#                 zip_code,
#                 lat,
#                 lon,
#                 healthcare_expenses,
#                 healthcare_coverage,
#                 income,
#                 datetime.now(),
#                 datetime.now()
#             )
#         )

#         conn.commit()

#         # Store details in session_state so they survive the rerun and
#         # are displayed at the top of the page above the (now-cleared) form.
#         st.session_state["last_patient"] = {
#             "id": new_id,
#             "first": first,
#             "middle": middle,
#             "last": last
#         }

#         st.rerun()

#     except Exception as e:
#         st.error(e)

#     finally:
#         if cursor:
#             cursor.close()
#         if conn:
#             conn.close()

import uuid
import psycopg2
import streamlit as st
from datetime import datetime, date
import sys
import os

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

sys.path.insert(0, os.path.join(PROJECT_ROOT, "Datainjetion"))

from config import DB_CONFIG

st.set_page_config(page_title="Patient Registration", layout="wide")

st.title("Patient Registration")


# ----------------------------
# Database Connection
# ----------------------------
def get_connection():
    return psycopg2.connect(
        host=DB_CONFIG["host"],
        database=DB_CONFIG["database"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        port=DB_CONFIG["port"]
    )


# ----------------------------
# Get Patient
# ----------------------------
def get_patient(patient_id, birthdate):
    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT *
            FROM patients
            WHERE id = %s
            AND birthdate = %s
            """,
            (patient_id, birthdate)
        )

        row = cursor.fetchone()

        if row is None:
            return None

        columns = [desc[0] for desc in cursor.description]

        return dict(zip(columns, row))

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# ----------------------------
# Session State
# ----------------------------
if "patient" not in st.session_state:
    st.session_state["patient"] = None

if "last_patient" not in st.session_state:
    st.session_state["last_patient"] = None


# ----------------------------
# Main Options
# ----------------------------
option = st.radio(
    "Select Option",
    ["Already User", "New Registration"],
    horizontal=True
)

st.divider()


# ============================================================
# ALREADY USER
# ============================================================
if option == "Already User":

    st.header("Already User")

    with st.form("login_form"):

        patient_id = st.text_input("Patient ID")

        birthdate = st.date_input(
            "Date of Birth",
            value=date(2000, 1, 1),
            min_value=date(1900, 1, 1),
            max_value=date.today()
        )

        login = st.form_submit_button("Login")

    if login:

        if patient_id.strip() == "":
            st.warning("Enter Patient ID")

        else:

            patient = get_patient(
                patient_id.strip(),
                birthdate
            )

            if patient:

                st.session_state["patient"] = patient

                st.success("Login Successful!")

                st.rerun()

            else:

                st.error(
                    "Patient not found or Date of Birth is incorrect."
                )


    # ----------------------------
    # Patient Dashboard
    # ----------------------------
    if st.session_state["patient"] is not None:

        patient = st.session_state["patient"]

        st.divider()

        st.title(
            f"Welcome, {patient['first']} {patient['last']} 👋"
        )

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Patient ID",
                patient["id"]
            )

        with col2:
            st.metric(
                "Patient Name",
                f"{patient['first']} {patient['last']}"
            )

        with col3:
            st.metric(
                "Gender",
                patient["gender"]
            )

        with col4:
            st.metric(
                "Birth Date",
                str(patient["birthdate"])
            )

        st.divider()

        c1, c2 = st.columns(2)

        with c1:

            st.write("### Demographics")

            st.write(f"**Race:** {patient['race']}")
            st.write(f"**Ethnicity:** {patient['ethnicity']}")
            st.write(f"**Marital Status:** {patient['marital']}")

        with c2:

            st.write("### Address")

            st.write(f"**Address:** {patient['address']}")
            st.write(f"**City:** {patient['city']}")
            st.write(f"**State:** {patient['state']}")
            st.write(f"**ZIP:** {patient['zip']}")

        st.divider()

        st.write("### Patient Information")

        info_col1, info_col2 = st.columns(2)

        with info_col1:
            st.write(f"**Birth Place:** {patient['birthplace']}")
            st.write(f"**County:** {patient['county']}")
            st.write(f"**FIPS:** {patient['fips']}")
            st.write(f"**Latitude:** {patient['lat']}")
            st.write(f"**Longitude:** {patient['lon']}")

        with info_col2:
            st.write(
                f"**Healthcare Expenses:** "
                f"{patient['healthcare_expenses']}"
            )
            st.write(
                f"**Healthcare Coverage:** "
                f"{patient['healthcare_coverage']}"
            )
            st.write(f"**Income:** {patient['income']}")

        st.divider()

        if st.button("Logout"):
            st.session_state["patient"] = None
            st.rerun()


# ============================================================
# NEW REGISTRATION
# ============================================================
else:

    st.header("New Registration")


    # ----------------------------
    # Show confirmation
    # ----------------------------
    if st.session_state["last_patient"] is not None:

        p = st.session_state["last_patient"]

        st.success("Patient Added Successfully!")

        st.info(
            f"**Patient ID:** {p['id']}\n\n"
            f"**Name:** {p['first']} {p['middle']} {p['last']}"
        )


    # ----------------------------
    # Patient Form
    # ----------------------------
    with st.form("patient_form"):

        col1, col2, col3 = st.columns(3)

        with col1:

            birthdate = st.date_input(
                "Birth Date",
                value=date(2000, 1, 1),
                min_value=date(1900, 1, 1),
                max_value=date.today()
            )

            ssn = st.text_input("SSN")
            drivers = st.text_input("Driver License")
            passport = st.text_input("Passport")

        with col2:

            prefix = st.text_input("Prefix")
            first = st.text_input("First Name")
            middle = st.text_input("Middle Name")
            last = st.text_input("Last Name")
            suffix = st.text_input("Suffix")

        with col3:

            maiden = st.text_input("Maiden Name")

            marital = st.selectbox(
                "Marital Status",
                ["", "S", "M", "D", "W"]
            )

            race = st.text_input("Race")
            ethnicity = st.text_input("Ethnicity")

            gender = st.selectbox(
                "Gender",
                ["", "M", "F"]
            )

        birthplace = st.text_input("Birth Place")
        address = st.text_input("Address")

        col4, col5, col6 = st.columns(3)

        with col4:
            city = st.text_input("City")

        with col5:
            state = st.text_input("State")

        with col6:
            county = st.text_input("County")

        col7, col8, col9 = st.columns(3)

        with col7:
            fips = st.text_input("FIPS")

        with col8:
            zip_code = st.text_input("ZIP")

        with col9:
            lat = st.text_input("Latitude")

        col10, col11, col12 = st.columns(3)

        with col10:
            lon = st.text_input("Longitude")

        with col11:

            healthcare_expenses = st.number_input(
                "Healthcare Expenses",
                min_value=0.0,
                value=0.0
            )

        with col12:

            healthcare_coverage = st.number_input(
                "Healthcare Coverage",
                min_value=0.0,
                value=0.0
            )

        income = st.number_input(
            "Income",
            min_value=0,
            value=0
        )

        submit = st.form_submit_button("Save Patient")


    # ----------------------------
    # Insert into PostgreSQL
    # ----------------------------
    if submit:

        conn = None
        cursor = None

        try:

            new_id = str(uuid.uuid4())

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO patients
                (
                    id,
                    birthdate,
                    ssn,
                    drivers,
                    passport,
                    prefix,
                    first,
                    middle,
                    last,
                    suffix,
                    maiden,
                    marital,
                    race,
                    ethnicity,
                    gender,
                    birthplace,
                    address,
                    city,
                    state,
                    county,
                    fips,
                    zip,
                    lat,
                    lon,
                    healthcare_expenses,
                    healthcare_coverage,
                    income,
                    created_at,
                    updated_at
                )

                VALUES
                (
                    %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,
                    %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,
                    %s,%s,%s,%s,%s,%s,%s,%s,%s
                )
                """,
                (
                    new_id,
                    birthdate,
                    ssn,
                    drivers,
                    passport,
                    prefix,
                    first,
                    middle,
                    last,
                    suffix,
                    maiden,
                    marital,
                    race,
                    ethnicity,
                    gender,
                    birthplace,
                    address,
                    city,
                    state,
                    county,
                    fips,
                    zip_code,
                    lat,
                    lon,
                    healthcare_expenses,
                    healthcare_coverage,
                    income,
                    datetime.now(),
                    datetime.now()
                )
            )

            conn.commit()

            st.session_state["last_patient"] = {
                "id": new_id,
                "first": first,
                "middle": middle,
                "last": last
            }

            st.rerun()

        except Exception as e:

            if conn:
                conn.rollback()

            st.error(e)

        finally:

            if cursor:
                cursor.close()

            if conn:
                conn.close()
