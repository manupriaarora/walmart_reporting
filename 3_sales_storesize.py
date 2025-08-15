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
            store_size,
            sum(store_weekly_sales) as total_store_sales
            FROM mart.walmart_fact_table
            where vrsn_end_date is NULL
            group by store_size
            order by store_size
            """)
# result = cur.fetchone()  # returns a tuple like (count,)
# count = result[0]
data = cur.fetchall()

df = pd.DataFrame(data, columns=["store_size", "total_store_sales"])
print(df)
plt.figure(figsize=(10, 6))
plt.fill_between(df["store_size"], df["total_store_sales"], color='skyblue', alpha=0.5)
plt.plot(df["store_size"], df["total_store_sales"], color='blue', marker='o')

plt.title("Total Weekly Sales by Store Size (Area Chart)")
plt.xlabel("Store Size")
plt.ylabel("Total Weekly Sales")
plt.grid(True)
plt.tight_layout()
formatter = plt.FuncFormatter(lambda val, pos: f'{math.floor(val*1e-6)}M')
plt.gca().yaxis.set_major_formatter(formatter)
plt.show()
