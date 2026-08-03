import streamlit as st
from datetime import date
from database import get_connection


# =====================================================
# Medical Supply Master
# =====================================================

SUPPLY_MASTER = {

    "Surgical Gloves": {
        "code": "SG001",
        "description": "Disposable Surgical Gloves"
    },

    "Syringe 5ml": {
        "code": "SY005",
        "description": "Disposable Syringe 5 ml"
    },

    "IV Set": {
        "code": "IV001",
        "description": "Intravenous Infusion Set"
    },

    "Oxygen Mask": {
        "code": "OM001",
        "description": "Adult Oxygen Mask"
    },

    "Gauze Roll": {
        "code": "GR001",
        "description": "Sterile Gauze Roll"
    },

    "Bandage": {
        "code": "BD001",
        "description": "Elastic Bandage"
    },

    "Cotton": {
        "code": "CT001",
        "description": "Sterile Cotton"
    },

    "Face Mask": {
        "code": "FM001",
        "description": "Disposable Face Mask"
    }

}


def supplies_page(patient):

    st.subheader("🏥 Medical Supplies")

    conn = get_connection()
    cursor = conn.cursor()

    # ===================================================
    # Previous Supplies
    # ===================================================

    cursor.execute(
        """
        SELECT
            date,
            description,
            quantity
        FROM supplies
        WHERE patient=%s
        ORDER BY date DESC
        """,
        (patient["id"],)
    )

    rows = cursor.fetchall()

    if rows:

        st.write("### Previously Issued Supplies")

        st.dataframe(
            rows,
            use_container_width=True
        )

    else:

        st.info("No supplies issued.")

    st.divider()

    issue_supply = st.checkbox(
        "Issue Medical Supplies"
    )

    if not issue_supply:

        cursor.close()
        conn.close()
        return

    # ===================================================

    with st.form("supplies_form"):

        supply_date = st.date_input(
            "Issue Date",
            value=date.today()
        )

        encounter = st.text_input(
            "Encounter ID"
        )

        supply = st.selectbox(
            "Medical Supply",
            list(SUPPLY_MASTER.keys())
        )

        info = SUPPLY_MASTER[supply]

        st.text_input(
            "Supply Code",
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
            value=1,
            step=1
        )

        submitted = st.form_submit_button(
            "Issue Supply"
        )

    if submitted:

        try:

            cursor.execute(
                """
                INSERT INTO supplies
                (
                    date,
                    patient,
                    encounter,
                    code,
                    description,
                    quantity
                )

                VALUES

                (
                    %s,%s,%s,%s,%s,%s
                )
                """,

                (

                    supply_date,
                    patient["id"],
                    encounter,
                    info["code"],
                    info["description"],
                    quantity

                )

            )

            conn.commit()

            st.success("Medical Supply Issued Successfully")

            st.rerun()

        except Exception as e:

            conn.rollback()
            st.error(e)

    cursor.close()
    conn.close()