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
                FLOOR(f.temperature) AS temperature_bucket,
                EXTRACT(YEAR FROM d.date) AS year,
                SUM(f.store_weekly_sales) AS total_sales
            FROM mart.walmart_fact_table f
            JOIN mart.walmart_date_dim d
            ON f.date_id = d.date_id
            WHERE f.vrsn_end_date IS NULL
            GROUP BY temperature_bucket, year
            ORDER BY temperature_bucket, year; 
            """)

data = cur.fetchall()

# Load into a DataFrame
df = pd.DataFrame(data, columns=["temperature_bucket", "year", "total_sales"])
print(df)

pivot_df = df.pivot(index="temperature_bucket", columns="year", values="total_sales").fillna(0)
print(pivot_df)

labels = pivot_df.index.astype(str)  # temperature buckets
x = np.arange(len(labels))  # label locations
width = 0.15

fig, ax = plt.subplots(figsize=(12, 6))
# Plot each year as separate bars
for i, year in enumerate(pivot_df.columns):
    sales = pivot_df[year]
    ax.bar(x + i*width, sales, width, label=str(year))

# Axis labels and title
ax.set_xlabel("Temperature (°F)")
ax.set_ylabel("Total Weekly Sales")
ax.set_title("Weekly Sales by Temperature Bucket and Year")
ax.set_xticks(x + width * (len(pivot_df.columns)-1)/2)
ax.set_xticklabels(labels, rotation=90)
ax.legend(title="Year")
formatter = plt.FuncFormatter(lambda val, pos: f'{math.floor(val*1e-6)}M')
plt.gca().yaxis.set_major_formatter(formatter)
plt.tight_layout()
plt.show()