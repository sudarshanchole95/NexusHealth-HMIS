from database import get_connection


def patient_structure(cursor):

    cursor.execute("""
        SELECT
            column_name,
            data_type
        FROM information_schema.columns
        WHERE table_name = 'patients'
        ORDER BY ordinal_position;
    """)

    columns = cursor.fetchall()

    print("\n" + "=" * 60)
    print("          PATIENTS TABLE STRUCTURE")
    print("=" * 60)

    print(f"{'COLUMN NAME':<35}{'DATA TYPE'}")
    print("-" * 60)

    for column_name, data_type in columns:
        print(f"{column_name:<35}{data_type}")

    print("=" * 60)


def main():

    connection = get_connection()
    cursor = connection.cursor()

    try:
        patient_structure(cursor)

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()