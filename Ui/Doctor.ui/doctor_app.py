import streamlit as st

from database import get_connection

from doctor_pages.conditions import conditions_page
from doctor_pages.allergies import allergies_page
from doctor_pages.careplans import careplans_page
from doctor_pages.devices import devices_page
from doctor_pages.imaging import imaging_page
from doctor_pages.immunizations import immunizations_page
from doctor_pages.medications import medications_page
from doctor_pages.supplies import supplies_page

st.set_page_config(
    page_title="NexusHealth Doctor Portal",
    page_icon="🩺",
    layout="wide"
)


# -------------------- SESSION --------------------

if "patient" not in st.session_state:
    st.session_state.patient = None


# -------------------- DATABASE --------------------

def get_patient(patient_id):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute(
            """
            SELECT *
            FROM patients
            WHERE id=%s
            """,
            (patient_id,)
        )

        row = cursor.fetchone()

        if row is None:
            return None

        columns = [desc[0] for desc in cursor.description]

        patient = dict(zip(columns, row))

        return patient

    finally:

        cursor.close()
        conn.close()


# -------------------- HEADER --------------------

st.title("🩺 NexusHealth Doctor Portal")

st.markdown("---")


# -------------------- SIDEBAR --------------------

st.sidebar.title("Doctor Dashboard")

patient_id = st.sidebar.text_input(
    "Patient ID"
)

if st.sidebar.button("Search Patient"):

    if patient_id.strip() == "":

        st.sidebar.warning("Enter Patient ID")

    else:

        patient = get_patient(patient_id)

        if patient:

            st.session_state.patient = patient
            st.sidebar.success("Patient Loaded Successfully")

        else:

            st.session_state.patient = None
            st.sidebar.error("Patient Not Found")


# -------------------- NO PATIENT --------------------

if st.session_state.patient is None:

    st.info("Search a patient using the left sidebar.")

    st.stop()


patient = st.session_state.patient


# -------------------- PATIENT DETAILS --------------------

st.subheader("Patient Information")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Patient ID", patient["id"])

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


# -------------------- MODULES --------------------

tabs = st.tabs(
    [
        "Conditions",
        "Allergies",
        "Care Plans",
        "Medications",
        "Devices",
        "Imaging Studies",
        "Immunizations",
        "Supplies"
    ]
)


with tabs[0]:
    conditions_page(patient)

with tabs[1]:
    allergies_page(patient)

with tabs[2]:
    careplans_page(patient)

with tabs[3]:
    medications_page(patient)

with tabs[4]:
    devices_page(patient)

with tabs[5]:
    imaging_page(patient)

with tabs[6]:
    immunizations_page(patient)

with tabs[7]:
    supplies_page(patient)