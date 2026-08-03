# from database import get_connection


# def database_summary(cursor):

#     cursor.execute("""
#         SELECT table_name
#         FROM information_schema.tables
#         WHERE table_schema = 'public'
#         ORDER BY table_name;
#     """)

#     tables = cursor.fetchall()

#     print("\n" + "=" * 60)
#     print("           AWS RDS DATABASE SUMMARY")
#     print("=" * 60)

#     print(f"\nTotal Tables : {len(tables)}\n")

#     print(f"{'TABLE NAME':<30}{'ROWS':>15}")
#     print("-" * 45)

#     total_rows = 0

#     for table in tables:

#         table_name = table[0]

#         cursor.execute(f'SELECT COUNT(*) FROM "{table_name}"')

#         row_count = cursor.fetchone()[0]

#         total_rows += row_count

#         print(f"{table_name:<30}{row_count:>15}")

#     print("-" * 45)
#     print(f"{'TOTAL RECORDS':<30}{total_rows:>15}")
#     print("=" * 60)


# def main():

#     connection = get_connection()
#     cursor = connection.cursor()

#     try:

#         database_summary(cursor)

#     except Exception as e:

#         print("Error :", e)

#     finally:

#         cursor.close()
#         connection.close()


# if __name__ == "__main__":
#     main()

from database import get_connection


def patient_ids(cursor):

    cursor.execute("""
        SELECT id
        FROM patients
        ORDER BY id
        LIMIT 10;
    """)

    patients = cursor.fetchall()

    print("\n" + "=" * 50)
    print("        TOP 10 PATIENT IDs")
    print("=" * 50)

    for i, patient in enumerate(patients, start=1):
        print(f"{i}. {patient[0]}")

    print("=" * 50)


def main():

    connection = get_connection()
    cursor = connection.cursor()

    try:
        patient_ids(cursor)

    except Exception as e:
        print("Error :", e)

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()