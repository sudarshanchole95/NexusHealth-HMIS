import psycopg2
from config import DB_CONFIG


# ==========================================
# DATABASE CONNECTION
# ==========================================

conn = psycopg2.connect(
    host=DB_CONFIG["host"],
    database=DB_CONFIG["database"],
    user=DB_CONFIG["user"],
    password=DB_CONFIG["password"],
    port=DB_CONFIG["port"]
)

cur = conn.cursor()


# ==========================================================
# ALLERGIES TABLE
# ==========================================================

print("\n" + "=" * 60)
print("ALLERGIES TABLE STRUCTURE")
print("=" * 60)

query = """
SELECT
    column_name,
    data_type
FROM information_schema.columns
WHERE table_name = 'allergies'
ORDER BY ordinal_position;
"""

cur.execute(query)

for column_name, data_type in cur.fetchall():
    print(f"{column_name:<30} {data_type}")


# ==========================================
# TOTAL ALLERGY RECORDS
# ==========================================

print("\n" + "=" * 60)
print("TOTAL ALLERGY RECORDS")
print("=" * 60)

cur.execute("""
    SELECT COUNT(*)
    FROM allergies;
""")

total_allergies = cur.fetchone()[0]

print(f"Total records: {total_allergies:,}")


# ==========================================
# UNIQUE ALLERGY PATIENTS
# ==========================================

print("\n" + "=" * 60)
print("UNIQUE PATIENTS WITH ALLERGIES")
print("=" * 60)

cur.execute("""
    SELECT COUNT(DISTINCT patient)
    FROM allergies;
""")

unique_allergy_patients = cur.fetchone()[0]

print(
    f"Unique patients: "
    f"{unique_allergy_patients:,}"
)


# ==========================================
# SAMPLE ALLERGIES
# ==========================================

print("\n" + "=" * 60)
print("SAMPLE ALLERGIES")
print("=" * 60)

cur.execute("""
    SELECT *
    FROM allergies
    LIMIT 5;
""")

for row in cur.fetchall():
    print(row)


# ==========================================================
# MEDICATIONS TABLE
# ==========================================================

print("\n" + "=" * 60)
print("MEDICATIONS TABLE STRUCTURE")
print("=" * 60)

query = """
SELECT
    column_name,
    data_type
FROM information_schema.columns
WHERE table_name = 'medications'
ORDER BY ordinal_position;
"""

cur.execute(query)

for column_name, data_type in cur.fetchall():
    print(f"{column_name:<30} {data_type}")


# ==========================================
# TOTAL MEDICATION RECORDS
# ==========================================

print("\n" + "=" * 60)
print("TOTAL MEDICATION RECORDS")
print("=" * 60)

cur.execute("""
    SELECT COUNT(*)
    FROM medications;
""")

total_medications = cur.fetchone()[0]

print(
    f"Total records: "
    f"{total_medications:,}"
)


# ==========================================
# UNIQUE MEDICATION PATIENTS
# ==========================================

print("\n" + "=" * 60)
print("UNIQUE PATIENTS WITH MEDICATIONS")
print("=" * 60)

cur.execute("""
    SELECT COUNT(DISTINCT patient)
    FROM medications;
""")

unique_medication_patients = cur.fetchone()[0]

print(
    f"Unique patients: "
    f"{unique_medication_patients:,}"
)


# ==========================================
# SAMPLE MEDICATIONS
# ==========================================

print("\n" + "=" * 60)
print("SAMPLE MEDICATIONS")
print("=" * 60)

cur.execute("""
    SELECT *
    FROM medications
    LIMIT 5;
""")

for row in cur.fetchall():
    print(row)


# ==========================================
# CLOSE CONNECTION
# ==========================================

cur.close()
conn.close()

print("\n" + "=" * 60)
print("DATABASE CONNECTION CLOSED")
print("=" * 60)