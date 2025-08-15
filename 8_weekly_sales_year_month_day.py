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
                SUM(f.store_weekly_sales) AS weekly_sales
            FROM mart.walmart_fact_table f
            JOIN mart.walmart_date_dim d
            ON f.date_id = d.date_id
            WHERE f.vrsn_end_date IS NULL
            GROUP BY year
            order by year
            """)

data = cur.fetchall()

# Load into a DataFrame
df = pd.DataFrame(data, columns=["year", "weekly_sales"])
print(df)

df.fillna(0, inplace=True)

df.set_index('year', inplace=True)
# Scale down to millions
df_billions = df.apply(pd.to_numeric) / 1_000_000_000

# Plot grouped bar chart
ax = df_billions.plot(kind='bar', figsize=(12, 6))

plt.title('Weekly Sales by Year')
plt.xlabel('Year')
plt.ylabel('Total weekly sales')
plt.grid(axis='y', linestyle='--', alpha=0.7)
formatter = plt.FuncFormatter(lambda val, pos: f'{val:.1f}B')
plt.gca().yaxis.set_major_formatter(formatter)

# Add labels on top of the bars
for container in ax.containers:
    print(container)
    ax.bar_label(container, fmt='%.2fB', padding=3, fontsize=10)

plt.tight_layout()
plt.show()


cur.execute("""
            SELECT 
                EXTRACT(MONTH FROM d.date) AS month,
                SUM(f.store_weekly_sales) AS weekly_sales
            FROM mart.walmart_fact_table f
            JOIN mart.walmart_date_dim d
            ON f.date_id = d.date_id
            WHERE f.vrsn_end_date IS NULL
            GROUP BY month
            order by month
            """)

data = cur.fetchall()

# Load into a DataFrame
df = pd.DataFrame(data, columns=["month", "weekly_sales"])
print(df)

df.fillna(0, inplace=True)

df.set_index('month', inplace=True)
# Scale down to millions
df_billions = df.apply(pd.to_numeric) / 1_000_000_000

# Plot grouped bar chart
ax = df_billions.plot(kind='bar', figsize=(12, 6))

plt.title('Weekly Sales by Month')
plt.xlabel('Month')
plt.ylabel('Total weekly sales')
plt.grid(axis='y', linestyle='--', alpha=0.7)
formatter = plt.FuncFormatter(lambda val, pos: f'{val:.1f}B')
plt.gca().yaxis.set_major_formatter(formatter)

# Add labels on top of the bars
for container in ax.containers:
    print(container)
    ax.bar_label(container, fmt='%.2fB', padding=3, fontsize=10)

plt.tight_layout()
plt.show()

cur.execute("""
            SELECT 
                EXTRACT(DAY FROM d.date) AS day,
                SUM(f.store_weekly_sales) AS weekly_sales
            FROM mart.walmart_fact_table f
            JOIN mart.walmart_date_dim d
            ON f.date_id = d.date_id
            WHERE f.vrsn_end_date IS NULL
            GROUP BY day
            order by day
            """)

data = cur.fetchall()

# Load into a DataFrame
df = pd.DataFrame(data, columns=["day", "weekly_sales"])
print(df)

df.fillna(0, inplace=True)

df.set_index('day', inplace=True)
# Scale down to millions
df_millions = df.apply(pd.to_numeric) / 1_000_000

# Plot grouped bar chart
ax = df_millions.plot(kind='bar', figsize=(12, 6))

plt.title('Weekly Sales by day')
plt.xlabel('Day')
plt.ylabel('Total weekly sales')
plt.grid(axis='y', linestyle='--', alpha=0.7)
formatter = plt.FuncFormatter(lambda val, pos: f'{val:.0f}M')
plt.gca().yaxis.set_major_formatter(formatter)

# Add labels on top of the bars
for container in ax.containers:
    print(container)
    ax.bar_label(container, fmt='%.0fM', padding=3, fontsize=10, rotation=90)

plt.tight_layout()
plt.show()



