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
                SUM(f.markdown1) AS markdown1_sales,
                SUM(f.markdown2) AS markdown2_sales,
                SUM(f.markdown3) AS markdown3_sales,
                SUM(f.markdown4) AS markdown4_sales,
                SUM(f.markdown5) AS markdown5_sales,
            FROM mart.walmart_fact_table f
            JOIN mart.walmart_date_dim d
            ON f.date_id = d.date_id
            WHERE f.vrsn_end_date IS NULL
            GROUP BY year
            ORDER BY year
            """)

data = cur.fetchall()

# Load into a DataFrame
df = pd.DataFrame(data, columns=["year", "markdown1_sales", "markdown2_sales", "markdown3_sales", "markdown4_sales", "markdown5_sales"])
print(df)
df.fillna(0, inplace=True)

df.set_index('year', inplace=True)
# Scale down to millions
df_millions = df.apply(pd.to_numeric) / 1_000_000_000

# Plot grouped bar chart
ax = df_millions.plot(kind='bar', figsize=(12, 6))

plt.title('Yearly Markdown Sales (Markdown1 to Markdown5)')
plt.xlabel('Year')
plt.ylabel('Total Markdown Sales')
plt.legend(title='Markdown Type')
plt.grid(axis='y', linestyle='--', alpha=0.7)
formatter = plt.FuncFormatter(lambda val, pos: f'{val:.1f}B')
plt.gca().yaxis.set_major_formatter(formatter)
plt.tight_layout()
plt.show()