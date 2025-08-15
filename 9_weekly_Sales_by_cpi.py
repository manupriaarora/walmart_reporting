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
                cpi,
                SUM(store_weekly_sales) AS weekly_sales
            FROM mart.walmart_fact_table
            WHERE vrsn_end_date IS NULL
            GROUP BY cpi
            order by cpi
            """)

data = cur.fetchall()

# Load into a DataFrame
df = pd.DataFrame(data, columns=["cpi", "weekly_sales"])
print(df)
df.fillna(0, inplace=True)
df['weekly_sales'] = pd.to_numeric(df['weekly_sales'], errors='coerce').fillna(0)
df['cpi'] = pd.to_numeric(df['cpi'], errors='coerce').fillna(0)

# Set CPI as index for plotting
df.set_index('cpi', inplace=True)

# Scale sales to millions for better readability on the chart
df_millions = df / 1_000_000

ax = df_millions.plot(kind='line', linestyle='--', marker='o', figsize=(12,6), color='blue', markersize=1)

# Titles and labels
ax.set_title('Weekly Sales by CPI', fontsize=16)
ax.set_xlabel('CPI', fontsize=12)
ax.set_ylabel('Total Weekly Sales (Millions)', fontsize=12)

# Grid styling
ax.grid(axis='y', linestyle='--', alpha=0.7)

# Format y-axis labels with millions suffix
formatter = plt.FuncFormatter(lambda val, pos: f'{val:.1f}M')
ax.yaxis.set_major_formatter(formatter)

# Add data labels on top of bars with correct formatting
for container in ax.containers:
    ax.bar_label(container, fmt='%.2fM', padding=3, fontsize=10)

# Show legend for the line plot
ax.legend()

plt.tight_layout()
plt.show()