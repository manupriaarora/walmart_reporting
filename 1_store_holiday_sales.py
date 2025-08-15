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
        SELECT f.store_id as store_id,
            SUM(CASE WHEN d.is_holiday = 'TRUE' THEN f.store_weekly_sales ELSE 0 END) AS holiday_weekly_sales,
            SUM(CASE WHEN d.is_holiday = 'FALSE' THEN f.store_weekly_sales ELSE 0 END) AS working_weekly_sales
        FROM mart.walmart_fact_table AS f
        JOIN mart.walmart_date_dim AS d
        ON f.date_id = d.date_id
        WHERE f.vrsn_end_date IS NULL
        GROUP BY f.store_id
        ORDER BY f.store_id
            """)

# result = cur.fetchone()  # returns a tuple like (count,)
# count = result[0]
data = cur.fetchall()

df = pd.DataFrame(data, columns=["store_id", "holiday_weekly_sales", "working_weekly_sales"])
df.index = df.index + 1
print(df)

labels = df["store_id"].astype(str)
x = np.arange(len(labels))
width = 0.35

working_sales = df["working_weekly_sales"].fillna(0)
holiday_sales = df["holiday_weekly_sales"].fillna(0)

print(working_sales)
print(holiday_sales)
# Create the plot
fig, ax = plt.subplots(figsize=(8, 6))
ax.bar(x - width/2, working_sales, width, label='Working Day Sales')
ax.bar(x + width/2, holiday_sales, width, label='Holiday Sales')

# Add labels and title
ax.set_xlabel("Store ID")
ax.set_ylabel("Total Sales")
ax.set_title("Total Weekly Sales by Store: Holiday vs Working Day")

tick_positions = range(1, len(df) + 1, 5)  # every 5th bar
tick_labels = df.index[tick_positions].astype(str)  # convert to string if numeric

plt.xticks(tick_positions, tick_labels, rotation=45, ha='right')

ax.set_xticklabels(tick_labels)
ax.legend()
formatter = plt.FuncFormatter(lambda val, pos: f'{math.floor(val*1e-6)}M')
plt.gca().yaxis.set_major_formatter(formatter)
plt.tight_layout()
plt.show()
