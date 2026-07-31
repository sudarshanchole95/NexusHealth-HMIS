from database import get_connection


def show_tables(cursor):

    print("\n========== TABLES ==========\n")

    cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema='public'
        ORDER BY table_name;
    """)

    tables = cursor.fetchall()

    for table in tables:
        print(table[0])


def table_structure(cursor, table_name):

    print(f"\n========== {table_name.upper()} STRUCTURE ==========\n")

    cursor.execute("""
        SELECT column_name,
               data_type
        FROM information_schema.columns
        WHERE table_name=%s
        ORDER BY ordinal_position;
    """, (table_name,))

    columns = cursor.fetchall()

    for column_name, data_type in columns:
        print(f"{column_name:30} {data_type}")


def table_count(cursor, table_name):

    cursor.execute(f'SELECT COUNT(*) FROM "{table_name}";')

    count = cursor.fetchone()[0]

    print(f"\nTotal Rows in {table_name} : {count}")


def sample_data(cursor, table_name):

    print(f"\n========== SAMPLE DATA ({table_name}) ==========\n")

    cursor.execute(f'SELECT * FROM "{table_name}" LIMIT 5;')

    rows = cursor.fetchall()

    for row in rows:
        print(row)


def main():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        show_tables(cursor)

        table = input("\nEnter Table Name : ").strip().lower()

        table_structure(cursor, table)

        table_count(cursor, table)

        sample_data(cursor, table)

    except Exception as e:

        print("\nERROR :", e)

    finally:

        cursor.close()

        connection.close()


if __name__ == "__main__":
    main()