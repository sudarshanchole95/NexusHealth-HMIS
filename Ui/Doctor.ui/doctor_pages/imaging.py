import streamlit as st
import uuid
from datetime import date
from database import get_connection


# ==========================================================
# Imaging Master
# ==========================================================

IMAGING_MASTER = {

    "Chest X-Ray": {
        "modality_code": "DX",
        "modality_description": "Digital Radiography",
        "bodysite_code": "51185008",
        "bodysite_description": "Chest",
        "procedure_code": "399208008",
        "sop_code": "1.2.840.10008.5.1.4.1.1.1",
        "sop_description": "Digital X-Ray Image Storage"
    },

    "CT Brain": {
        "modality_code": "CT",
        "modality_description": "Computed Tomography",
        "bodysite_code": "12738006",
        "bodysite_description": "Brain",
        "procedure_code": "77477000",
        "sop_code": "1.2.840.10008.5.1.4.1.1.2",
        "sop_description": "CT Image Storage"
    },

    "MRI Brain": {
        "modality_code": "MR",
        "modality_description": "Magnetic Resonance Imaging",
        "bodysite_code": "12738006",
        "bodysite_description": "Brain",
        "procedure_code": "113091000",
        "sop_code": "1.2.840.10008.5.1.4.1.1.4",
        "sop_description": "MR Image Storage"
    },

    "Ultrasound Abdomen": {
        "modality_code": "US",
        "modality_description": "Ultrasound",
        "bodysite_code": "818983003",
        "bodysite_description": "Abdomen",
        "procedure_code": "16310003",
        "sop_code": "1.2.840.10008.5.1.4.1.1.6.1",
        "sop_description": "Ultrasound Image Storage"
    }

}


def imaging_page(patient):

    st.subheader("🩻 Imaging Studies")

    conn = get_connection()
    cursor = conn.cursor()

    # ==========================================
    # Previous Imaging Studies
    # ==========================================

    cursor.execute("""
        SELECT
            date,
            modality_description,
            bodysite_description,
            sop_description
        FROM imaging_studies
        WHERE patient=%s
        ORDER BY date DESC
    """, (patient["id"],))

    rows = cursor.fetchall()

    if rows:

        st.write("### Previous Imaging Studies")
        st.dataframe(rows, use_container_width=True)

    else:

        st.info("No imaging studies available.")

    st.divider()

    if not st.checkbox("Recommend Imaging Study"):

        cursor.close()
        conn.close()
        return

    with st.form("imaging_form"):

        imaging_date = st.date_input(
            "Imaging Date",
            value=date.today()
        )

        encounter = st.text_input("Encounter ID")

        study = st.selectbox(
            "Study",
            list(IMAGING_MASTER.keys())
        )

        info = IMAGING_MASTER[study]

        st.text_input(
            "Modality",
            value=info["modality_description"],
            disabled=True
        )

        st.text_input(
            "Body Site",
            value=info["bodysite_description"],
            disabled=True
        )

        st.text_input(
            "Procedure Code",
            value=info["procedure_code"],
            disabled=True
        )

        submitted = st.form_submit_button(
            "Request Imaging"
        )

    if submitted:

        try:

            cursor.execute("""

            INSERT INTO imaging_studies
            (
                id,
                date,
                patient,
                encounter,
                series_uid,
                bodysite_code,
                bodysite_description,
                modality_code,
                modality_description,
                instance_uid,
                sop_code,
                sop_description,
                procedure_code
            )

            VALUES

            (
                %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
            )

            """,

            (

                str(uuid.uuid4()),
                imaging_date,
                patient["id"],
                encounter,
                str(uuid.uuid4()),
                info["bodysite_code"],
                info["bodysite_description"],
                info["modality_code"],
                info["modality_description"],
                str(uuid.uuid4()),
                info["sop_code"],
                info["sop_description"],
                info["procedure_code"]

            ))

            conn.commit()

            st.success("Imaging Study Requested Successfully")

            st.rerun()

        except Exception as e:

            conn.rollback()
            st.error(e)

    cursor.close()
    conn.close()