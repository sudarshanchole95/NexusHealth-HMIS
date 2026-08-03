# import math
# import os
# import re
# import pandas as pd
# from tqdm import tqdm
# from psycopg2.extras import execute_values

# from database import get_connection

# # ==========================================================
# # CONFIGURATION
# # ==========================================================

# BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# RAW_DATA_FOLDER = os.path.join(BASE_DIR, "..", "Rawdata")

# UPLOAD_ORDER = [
#     "organizations.csv",
#     "providers.csv",
#     "payers.csv",
#     "patients.csv",
#     "payer_transitions.csv",
#     "encounters.csv",
#     "conditions.csv",
#     "allergies.csv",
#     "careplans.csv",
#     "devices.csv",
#     "imaging_studies.csv",
#     "immunizations.csv",
#     "medications.csv",
#     "observations.csv",
#     "procedures.csv",
#     "supplies.csv",
#     "claims.csv",
#     "claims_transactions.csv"
# ]

# CHUNK_SIZE = 5000


# # ==========================================================
# # CLEAN COLUMN NAME
# # ==========================================================

# def clean_column(column):

#     column = column.strip().lower()

#     column = column.replace(" ", "_")

#     column = column.replace("-", "_")

#     column = re.sub(r"[^a-zA-Z0-9_]", "", column)

#     return column


# # ==========================================================
# # CREATE TABLE
# # ==========================================================

# def create_table(cursor, table_name, dataframe):

#     columns = []

#     # CSV Columns
#     for column in dataframe.columns:
#         columns.append(f'"{column}" TEXT')

#     # Metadata Columns
#     columns.append('"created_at" TIMESTAMP DEFAULT CURRENT_TIMESTAMP')
#     columns.append('"updated_at" TIMESTAMP DEFAULT CURRENT_TIMESTAMP')

#     query = f'''
#     CREATE TABLE IF NOT EXISTS "{table_name}" (
#         {",".join(columns)}
#     );
#     '''

#     cursor.execute(query)

# # ==========================================================
# # INSERT DATA
# # ==========================================================

# def insert_dataframe(cursor, table_name, dataframe):

#     dataframe = dataframe.where(pd.notnull(dataframe), None)

#     columns = ",".join(
#         [f'"{c}"' for c in dataframe.columns]
#     )

#     query = f'''
#     INSERT INTO "{table_name}"
#     ({columns})
#     VALUES %s
#     '''

#     values = []

#     for row in dataframe.itertuples(index=False):

#         values.append(

#             tuple(

#                 None if value == "" else value

#                 for value in row

#             )

#         )

#     execute_values(

#         cursor,

#         query,

#         values,

#         page_size=CHUNK_SIZE

#     )


# # ==========================================================
# # PROCESS SINGLE CSV
# # ==========================================================

# def upload_csv(file_path):

#     table_name = os.path.splitext(

#         os.path.basename(file_path)

#     )[0]

#     print("\n" + "=" * 60)
#     print(f"Uploading : {table_name}")
#     print("=" * 60)

#     reader = pd.read_csv(

#     file_path,

#     dtype=str,

#     keep_default_na=False,

#     chunksize=CHUNK_SIZE

# )

   

#     connection = get_connection()

#     cursor = connection.cursor()

#     try:

#         # Drop table for development
        

#         first_chunk = True
#         total_rows = 0

#         for chunk in tqdm(reader, desc=table_name):

#             chunk.columns = [
#                 clean_column(col)
#                 for col in chunk.columns
#             ]

#             if first_chunk:

#                 cursor.execute(
#                     f'DROP TABLE IF EXISTS "{table_name}" CASCADE;'
#                 )

#                 create_table(
#                     cursor,
#                     table_name,
#                     chunk
#                 )

#                 first_chunk = False

#             insert_dataframe(
#                 cursor,
#                 table_name,
#                 chunk
#             )

#             total_rows += len(chunk)
#             connection.commit()
#         connection.commit()

#         print(f"\nSUCCESS : {table_name}")

#         print(f"Rows Uploaded : {total_rows}")

#     except Exception as error:

#         connection.rollback()

#         print(f"\nFAILED : {table_name}")

#         print(error)

#     finally:

#         cursor.close()

#         connection.close()


# # ==========================================================
# # MAIN
# # ==========================================================

# def main():

#     print("=" * 70)

#     print("Healthcare CSV Upload Started")

#     print("=" * 70)

#     print(f"\nRaw Data Folder : {RAW_DATA_FOLDER}\n")

#     if not os.path.exists(RAW_DATA_FOLDER):

#         print("Rawdata folder not found.")

#         return

#     for file in UPLOAD_ORDER:

#         path = os.path.join(

#             RAW_DATA_FOLDER,

#             file

#         )

#         if os.path.exists(path):

#             upload_csv(path)

#         else:

#             print(f"{file} not found.")

#     print("\n" + "=" * 70)

#     print("Healthcare Data Upload Completed")

#     print("=" * 70)


# if __name__ == "__main__":

#     main()

import math
import os
import re
import pandas as pd
from psycopg2.extras import execute_values

from database import get_connection

# ==========================================================
# CONFIGURATION
# ==========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

RAW_DATA_FOLDER = os.path.join(BASE_DIR, "..", "Rawdata")

UPLOAD_ORDER = [
    "organizations.csv",
    "providers.csv",
    "payers.csv",
    "patients.csv",
    "payer_transitions.csv",
    "encounters.csv",
    "conditions.csv",
    "allergies.csv",
    "careplans.csv",
    "devices.csv",
    "imaging_studies.csv",
    "immunizations.csv",
    "medications.csv",
    "observations.csv",
    "procedures.csv",
    "supplies.csv",
    "claims.csv",
    "claims_transactions.csv"
]

CHUNK_SIZE = 5000


# ==========================================================
# CLEAN COLUMN NAME
# ==========================================================

def clean_column(column):

    column = column.strip().lower()

    column = column.replace(" ", "_")

    column = column.replace("-", "_")

    column = re.sub(r"[^a-zA-Z0-9_]", "", column)

    return column


# ==========================================================
# CREATE TABLE
# ==========================================================

def create_table(cursor, table_name, dataframe):

    columns = []

    # CSV Columns
    for column in dataframe.columns:
        columns.append(f'"{column}" TEXT')

    # Metadata Columns
    columns.append('"created_at" TIMESTAMP DEFAULT CURRENT_TIMESTAMP')
    columns.append('"updated_at" TIMESTAMP DEFAULT CURRENT_TIMESTAMP')

    query = f'''
    CREATE TABLE IF NOT EXISTS "{table_name}" (
        {",".join(columns)}
    );
    '''

    cursor.execute(query)

# ==========================================================
# INSERT DATA
# ==========================================================

def insert_dataframe(cursor, table_name, dataframe):

    dataframe = dataframe.where(pd.notnull(dataframe), None)

    columns = ",".join(
        [f'"{c}"' for c in dataframe.columns]
    )

    query = f'''
    INSERT INTO "{table_name}"
    ({columns})
    VALUES %s
    '''

    values = []

    for row in dataframe.itertuples(index=False):

        values.append(

            tuple(

                None if value == "" else value

                for value in row

            )

        )

    execute_values(

        cursor,

        query,

        values,

        page_size=CHUNK_SIZE

    )


# ==========================================================
# COUNT TOTAL CHUNKS IN FILE
# ==========================================================

def count_total_chunks(file_path, chunk_size):

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:

        total_lines = sum(1 for _ in f)

    # Subtract 1 for the header row
    total_rows = max(total_lines - 1, 0)

    total_chunks = math.ceil(total_rows / chunk_size) if total_rows > 0 else 0

    return total_rows, total_chunks


# ==========================================================
# PROCESS SINGLE CSV
# ==========================================================

def upload_csv(file_path):

    table_name = os.path.splitext(

        os.path.basename(file_path)

    )[0]

    total_rows_expected, total_chunks = count_total_chunks(
        file_path,
        CHUNK_SIZE
    )

    print("\n" + "=" * 60)
    print(f"Uploading : {table_name}")
    print(f"Total Chunks To Upload : {total_chunks}")
    print("=" * 60)

    reader = pd.read_csv(

    file_path,

    dtype=str,

    keep_default_na=False,

    chunksize=CHUNK_SIZE

)

   

    connection = get_connection()

    cursor = connection.cursor()

    success = False

    try:

        # Drop table for development
        

        first_chunk = True
        total_rows = 0
        chunk_number = 0

        for chunk in reader:

            chunk_number += 1

            chunk.columns = [
                clean_column(col)
                for col in chunk.columns
            ]

            if first_chunk:

                cursor.execute(
                    f'DROP TABLE IF EXISTS "{table_name}" CASCADE;'
                )

                create_table(
                    cursor,
                    table_name,
                    chunk
                )

                first_chunk = False

            insert_dataframe(
                cursor,
                table_name,
                chunk
            )

            total_rows += len(chunk)
            connection.commit()

            chunks_remaining = max(total_chunks - chunk_number, 0)

            print(f"Chunk {chunk_number}/{total_chunks} uploaded "
                  f"| Chunks Remaining : {chunks_remaining}")

        connection.commit()

        print(f"\nSUCCESS : {table_name}")

        print(f"Rows Uploaded : {total_rows}")

        success = True

    except Exception as error:

        connection.rollback()

        print(f"\nFAILED : {table_name}")

        print(error)

    finally:

        cursor.close()

        connection.close()

    return success


# ==========================================================
# MAIN
# ==========================================================

def main():

    print("=" * 70)

    print("Healthcare CSV Upload Started")

    print("=" * 70)

    print(f"\nRaw Data Folder : {RAW_DATA_FOLDER}\n")

    if not os.path.exists(RAW_DATA_FOLDER):

        print("Rawdata folder not found.")

        return

    total_files = len(UPLOAD_ORDER)

    completed_files = 0
    failed_files = 0
    skipped_files = 0

    for file in UPLOAD_ORDER:

        path = os.path.join(

            RAW_DATA_FOLDER,

            file

        )

        if os.path.exists(path):

            success = upload_csv(path)

            if success:
                completed_files += 1
            else:
                failed_files += 1

        else:

            print(f"{file} not found.")

            skipped_files += 1

    print("\n" + "=" * 70)

    print("Healthcare Data Upload Completed")

    print("=" * 70)

    print(f"\nTotal Files       : {total_files}")
    print(f"Uploaded Success  : {completed_files}")
    print(f"Failed            : {failed_files}")
    print(f"Skipped (missing) : {skipped_files}")


if __name__ == "__main__":

    main()

