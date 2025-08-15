import snowflake.connector
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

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
                TO_CHAR(d.date, 'Mon') AS month_name,
                EXTRACT(MONTH FROM d.date) AS month,
                s.store_type as store_type,
                SUM(f.store_weekly_sales) AS total_sales
            FROM mart.walmart_store_dim as s
            JOIN mart.walmart_fact_table f
            on s.store_id = f.store_id
            JOIN mart.walmart_date_dim d
            ON f.date_id = d.date_id
            WHERE f.vrsn_end_date IS NULL
            GROUP BY month_name, month, store_type
            ORDER BY month
            """)

data = cur.fetchall()

# Load into a DataFrame
df = pd.DataFrame(data, columns=["month_name", "month", "store_type", "total_sales"])
print(df)

pivot_df = df.pivot(index="month", columns="store_type", values="total_sales").fillna(0)
print(pivot_df)

# Scale down to millions
pivot_df_billions = pivot_df.apply(pd.to_numeric) / 1_000_000_000

print(pivot_df_billions)

# Plot
pivot_df_billions.plot(kind='line', marker='o', figsize=(10, 6))


# Set y-axis to show integer millions
formatter = plt.FuncFormatter(lambda val, pos: f'{int(val)}B')
plt.gca().yaxis.set_major_formatter(formatter)

# Add labels and title
plt.title('Monthly Sales by Store Type')
plt.xlabel('Month')
plt.ylabel('Total Sales')
plt.xticks(ticks=range(1, 13), labels=[
    'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
])  # Ensure months 1–12 show
plt.grid(True)
plt.legend(title='Store Type')
plt.tight_layout()
plt.show()