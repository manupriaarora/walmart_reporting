import snowflake.connector
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import matplotlib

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
                dept_id,
                SUM(store_weekly_sales) AS weekly_sales
            FROM mart.walmart_fact_table
            WHERE vrsn_end_date IS NULL
            GROUP BY dept_id
            order by dept_id
            """)

data = cur.fetchall()

# Load into a DataFrame
df = pd.DataFrame(data, columns=["dept_id", "weekly_sales"])
print(df)
df.fillna(0, inplace=True)
df['weekly_sales'] = pd.to_numeric(df['weekly_sales'], errors='coerce').fillna(0)

# Set CPI as index for plotting
df.set_index('dept_id', inplace=True)

# Scale sales to millions for better readability on the chart
df_billions = df / 1_000_000_000

colors = matplotlib.colormaps['tab20'].colors 
bar_colors = [colors[i % len(colors)] for i in range(len(df_billions))]

# Plot grouped bar chart
fig, ax = plt.subplots(figsize=(12, 6))
ax.bar(df_billions.index.astype(str), df_billions['weekly_sales'], color=bar_colors)


plt.title('Weekly Sales by Month')
plt.xlabel('Dept Id')
plt.ylabel('Total weekly sales')
plt.grid(axis='y', linestyle='--', alpha=0.7)

formatter = plt.FuncFormatter(lambda val, pos: f'{val:.1f}B')
plt.gca().yaxis.set_major_formatter(formatter)

tick_positions = range(0, len(df_billions), 5)  # every 5th bar
tick_labels = df_billions.index[tick_positions].astype(str)  # convert to string if numeric

plt.xticks(tick_positions, tick_labels, rotation=45, ha='right')

plt.tight_layout()
plt.show()
