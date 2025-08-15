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
            s.store_type as store_type,
            f.store_id as store_id,
            sum(f.store_weekly_sales) as total_store_sales
            FROM mart.walmart_fact_table f
            JOIN mart.walmart_store_dim s
            on s.store_id = f.store_id
            WHERE f.vrsn_end_date IS NULL
            GROUP BY s.store_type, f.store_id
            ORDER BY s.store_type
            """)

data = cur.fetchall()

# Load into a DataFrame
df = pd.DataFrame(data, columns=["store_type", "store_id", "total_store_sales"])
print(df)

# Optional: convert to millions for readability
df['total_store_sales_billion'] = df['total_store_sales'] / 1_000_000_000

df = df.sort_values(by=['store_type', 'store_id'])

# Assign a unique Y position (with spacing between store_types)
y_positions = []
store_labels = []
group_spacing = 2  # Space between groups
current_y = 0

store_type_positions = {}  # To label the group headers (A, B, C)
for store_type in df['store_type'].unique():
    store_type_positions[store_type] = current_y + 0.5  # Mid-point for label
    group = df[df['store_type'] == store_type]
    for _, row in group.iterrows():
        y_positions.append(current_y)
        store_labels.append(f"Store {int(row['store_id'])}")
        current_y += 1
    current_y += group_spacing  # Add spacing after group

df['y'] = y_positions

# Plotting
plt.figure(figsize=(18, 12))
colors = plt.cm.tab20.colors  # Use a palette of 20 colors and loop if needed
bar_colors = [colors[i % len(colors)] for i in range(len(df))]

plt.barh(df['y'], df['total_store_sales_billion'], color=bar_colors)

# Add sales value labels to bars
for i, (value, y) in enumerate(zip(df['total_store_sales_billion'], df['y'])):
    plt.text(value + 1, y, f"{int(value)}B", va='center', fontsize=9)

# Y-axis labels: store IDsLK'
plt.yticks(df['y'], store_labels)

# Add store_type labels as group headers
for store_type, ypos in store_type_positions.items():
    plt.text(-0.02, ypos, store_type, va='center', ha='right', fontsize=12, fontweight='bold')

# Aesthetic improvements
plt.xlabel("Total Weekly Sales (in Billions)")
plt.title("Weekly Sales by Type and Store", fontsize=14, fontweight='bold')
plt.grid(axis='x', linestyle='--', alpha=0.7)
plt.tight_layout()
plt.gca().invert_yaxis()  # Highest value at the top
plt.show()