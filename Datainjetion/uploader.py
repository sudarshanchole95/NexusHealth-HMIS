# import os
# import pandas as pd
# from tqdm import tqdm
# from psycopg2.extras import execute_values

# from database import get_connection
# from config import RAW_DATA_FOLDER, BATCH_SIZE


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


# def clean_column(name):
#     return (
#         name.strip()
#         .lower()
#         .replace(" ", "_")
#         .replace("-", "_")
#     )


# def create_table(cursor, table_name, df):

#     columns = []

#     for col in df.columns:
#         columns.append(f'"{clean_column(col)}" TEXT')

#     sql = f"""
#     CREATE TABLE IF NOT EXISTS {table_name}(
#         {",".join(columns)}
#     );
#     """

#     cursor.execute(sql)


# def insert_dataframe(cursor, table_name, df):

#     df.columns = [clean_column(c) for c in df.columns]

#     cols = ",".join([f'"{c}"' for c in df.columns])

#     values = [tuple(x) for x in df.fillna("").values]

#     sql = f"""
#     INSERT INTO {table_name}
#     ({cols})
#     VALUES %s
#     """

#     execute_values(
#         cursor,
#         sql,
#         values,
#         page_size=BATCH_SIZE
#     )


# def upload_csv(file_path):

#     table_name = os.path.splitext(os.path.basename(file_path))[0]

#     print(f"\nUploading {table_name}")

#     df = pd.read_csv(
#         file_path,
#         dtype=str,
#         low_memory=False
#     )

#     conn = get_connection()
#     cur = conn.cursor()

#     try:

#         create_table(cur, table_name, df)

#         insert_dataframe(cur, table_name, df)

#         conn.commit()

#         print(f"{len(df)} rows inserted.")

#     except Exception as e:

#         conn.rollback()
#         print(e)

#     finally:

#         cur.close()
#         conn.close()


# def main():

#     for file in tqdm(UPLOAD_ORDER):

#         path = os.path.join(RAW_DATA_FOLDER, file)

#         if os.path.exists(path):

#             upload_csv(path)

#         else:

#             print(f"{file} not found.")


# if __name__ == "__main__":
#     main()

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
#     column = re.sub(r'[^a-zA-Z0-9_]', '', column)

#     return column


# # ==========================================================
# # DETECT SQL DATA TYPE
# # ==========================================================

# def detect_type(series):

#     sample = series.dropna()

#     if len(sample) == 0:
#         return "TEXT"

#     try:
#         pd.to_numeric(sample)
#         return "DOUBLE PRECISION"
#     except:
#         pass

#     try:
#         pd.to_datetime(sample)
#         return "TIMESTAMP"
#     except:
#         pass

#     values = sample.astype(str).str.lower().unique()

#     if set(values).issubset({"true", "false"}):
#         return "BOOLEAN"

#     return "TEXT"


# # ==========================================================
# # CREATE TABLE
# # ==========================================================

# def create_table(cursor, table_name, dataframe):

#     columns = []

#     for column in dataframe.columns:

#         sql_type = detect_type(dataframe[column])

#         columns.append(
#             f'"{column}" {sql_type}'
#         )

#     query = f"""
#     CREATE TABLE IF NOT EXISTS "{table_name}"(
#         {",".join(columns)}
#     );
#     """

#     cursor.execute(query)


# # ==========================================================
# # INSERT DATA
# # ==========================================================

# def insert_dataframe(cursor, table_name, dataframe):

#     import numpy as np

#     dataframe = dataframe.replace({np.nan: None})

#     columns = ",".join(
#         [f'"{c}"' for c in dataframe.columns]
#     )

#     query = f"""
#     INSERT INTO "{table_name}"
#     ({columns})
#     VALUES %s
#     """

#     values = [
#         tuple(row)
#         for row in dataframe.values
#     ]

#     execute_values(
#         cursor,
#         query,
#         values,
#         page_size=CHUNK_SIZE
#     )


# # ==========================================================
# # PROCESS SINGLE FILE
# # ==========================================================

# def upload_csv(file_path):

#     table_name = os.path.splitext(
#         os.path.basename(file_path)
#     )[0]

#     print(f"\nUploading : {table_name}")

#     dataframe = pd.read_csv(
#         file_path,
#         dtype=str,
#         low_memory=False
#     )

#     dataframe.columns = [
#         clean_column(c)
#         for c in dataframe.columns
#     ]

#     connection = get_connection()

#     cursor = connection.cursor()

#     try:

#         create_table(
#             cursor,
#             table_name,
#             dataframe
#         )

#         total_rows = len(dataframe)

#         for start in tqdm(
#             range(0, total_rows, CHUNK_SIZE),
#             desc=table_name
#         ):

#             chunk = dataframe.iloc[
#                 start:start + CHUNK_SIZE
#             ]

#             insert_dataframe(
#                 cursor,
#                 table_name,
#                 chunk
#             )

#         connection.commit()

#         print(
#             f"SUCCESS : {table_name} ({total_rows} rows)"
#         )

#     except Exception as error:

#         connection.rollback()

#         print(
#             f"FAILED : {table_name}"
#         )

#         print(error)

#     finally:

#         cursor.close()

#         connection.close()


# # ==========================================================
# # MAIN
# # ==========================================================

# def main():

#     print("=" * 60)
#     print("Healthcare Data Upload Started")
#     print("=" * 60)

#     for file in UPLOAD_ORDER:

#         path = os.path.join(
#             RAW_DATA_FOLDER,
#             file
#         )

#         if os.path.exists(path):

#             upload_csv(path)

#         else:

#             print(f"{file} not found.")

#     print("\nAll files processed.")


# if __name__ == "__main__":

#     main()

import os
import re
import pandas as pd
from tqdm import tqdm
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
# PROCESS SINGLE CSV
# ==========================================================

def upload_csv(file_path):

    table_name = os.path.splitext(

        os.path.basename(file_path)

    )[0]

    print("\n" + "=" * 60)
    print(f"Uploading : {table_name}")
    print("=" * 60)

    dataframe = pd.read_csv(

        file_path,

        dtype=str,

        keep_default_na=False,

        low_memory=False

    )

    dataframe.columns = [

        clean_column(column)

        for column in dataframe.columns

    ]

    connection = get_connection()

    cursor = connection.cursor()

    try:

        # Drop table for development
        cursor.execute(

            f'DROP TABLE IF EXISTS "{table_name}" CASCADE;'

        )

        create_table(

            cursor,

            table_name,

            dataframe

        )

        total_rows = len(dataframe)

        for start in tqdm(

                range(0, total_rows, CHUNK_SIZE),

                desc=table_name,

                unit="rows"

        ):

            chunk = dataframe.iloc[

                start:start + CHUNK_SIZE

            ]

            insert_dataframe(

                cursor,

                table_name,

                chunk

            )

        connection.commit()

        print(f"\nSUCCESS : {table_name}")

        print(f"Rows Uploaded : {total_rows}")

    except Exception as error:

        connection.rollback()

        print(f"\nFAILED : {table_name}")

        print(error)

    finally:

        cursor.close()

        connection.close()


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

    for file in UPLOAD_ORDER:

        path = os.path.join(

            RAW_DATA_FOLDER,

            file

        )

        if os.path.exists(path):

            upload_csv(path)

        else:

            print(f"{file} not found.")

    print("\n" + "=" * 70)

    print("Healthcare Data Upload Completed")

    print("=" * 70)


if __name__ == "__main__":

    main()

