import snowflake.connector
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import math

from cryptography.hazmat.primitives import serialization

# Load your private key
with open("/Users/manupriyaarora/rsa_private_key.pem", "rb") as key_file:
    p_key = serialization.load_pem_private_key(
        key_file.read(),
        password=None
    )


conn = snowflake.connector.connect(
    user="********",
    account="*******",
    private_key=p_key,
    warehouse="COMPUTE_WH",
    database="walmart",
    schema="walmart_mart"
    )

cur = conn.cursor()
cur.execute("""
            SELECT 
                EXTRACT(YEAR FROM d.date) AS year,
                AVG(f.fuel_price) AS avg_fuel_price
            FROM mart.walmart_fact_table f
            JOIN mart.walmart_date_dim d
            ON f.date_id = d.date_id
            WHERE f.vrsn_end_date IS NULL
            GROUP BY year
            """)

data = cur.fetchall()

# Load into a DataFrame
df = pd.DataFrame(data, columns=["year", "avg_fuel_price"])
print(df)

plt.figure(figsize=(8, 6))

plt.pie(df['avg_fuel_price'], labels=df['year'], autopct='%1.1f%%', startangle=140)
plt.title('Fuel Price Distribution by Year')
plt.axis('equal')  # Equal aspect ratio ensures the pie chart is circular
plt.show()