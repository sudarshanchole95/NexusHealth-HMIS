import streamlit as st
from datetime import date
import uuid

from database import get_connection


# =========================================================
# Device Master
# =========================================================

DEVICE_MASTER = {

    "Blood Pressure Monitor": {
        "code": "86184003",
        "description": "Blood Pressure Monitor"
    },

    "Wheelchair": {
        "code": "705415003",
        "description": "Wheelchair"
    },

    "Hearing Aid": {
        "code": "710867006",
        "description": "Hearing Aid"
    },

    "Pacemaker": {
        "code": "14106009",
        "description": "Cardiac Pacemaker"
    },

    "Glucose Meter": {
        "code": "46680005",
        "description": "Blood Glucose Meter"
    },

    "Nebulizer": {
        "code": "40917007",
        "description": "Nebulizer"
    },

    "Insulin Pump": {
        "code": "705129002",
        "description": "Insulin Pump"
    }

}


def devices_page(patient):

    st.subheader("🩺 Medical Devices")

    conn = get_connection()
    cursor = conn.cursor()

    # =====================================================
    # Previous Devices
    # =====================================================

    cursor.execute(
        """
        SELECT
            start,
            stop,
            description,
            udi
        FROM devices
        WHERE patient=%s
        ORDER BY start DESC
        """,
        (patient["id"],)
    )

    rows = cursor.fetchall()

    if rows:

        st.write("### Previously Issued Devices")

        st.dataframe(
            rows,
            use_container_width=True
        )

    else:

        st.info("No medical devices issued.")

    st.divider()

    issue_device = st.checkbox(
        "Issue Medical Device"
    )

    if not issue_device:

        cursor.close()
        conn.close()

        return

    with st.form("device_form"):

        col1, col2 = st.columns(2)

        with col1:

            start = st.date_input(
                "Issue Date",
                value=date.today()
            )

        with col2:

            stop = st.date_input(
                "Expiry / Removal Date"
            )

        encounter = st.text_input(
            "Encounter ID"
        )

        device = st.selectbox(
            "Medical Device",
            list(DEVICE_MASTER.keys())
        )

        info = DEVICE_MASTER[device]

        st.text_input(
            "Device Code",
            value=info["code"],
            disabled=True
        )

        st.text_input(
            "Description",
            value=info["description"],
            disabled=True
        )

        quantity = st.number_input(
            "Quantity",
            min_value=1,
            value=1
        )

        submitted = st.form_submit_button(
            "Issue Device"
        )

    if submitted:

        try:

            for _ in range(quantity):

                cursor.execute(
                    """
                    INSERT INTO devices
                    (
                        start,
                        stop,
                        patient,
                        encounter,
                        code,
                        description,
                        udi
                    )

                    VALUES

                    (
                        %s,%s,%s,%s,%s,%s,%s
                    )
                    """,

                    (

                        start,
                        stop,
                        patient["id"],
                        encounter,
                        info["code"],
                        info["description"],
                        str(uuid.uuid4())

                    )

                )

            conn.commit()

            st.success("Device Issued Successfully")

            st.rerun()

        except Exception as e:

            conn.rollback()

            st.error(e)

    cursor.close()
    conn.close()