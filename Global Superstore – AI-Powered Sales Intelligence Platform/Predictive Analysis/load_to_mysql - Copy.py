import os
from dotenv import load_dotenv
import pandas as pd
import mysql.connector

load_dotenv()

import pandas as pd

df = pd.read_csv(r"path", encoding="latin1")


df['Order Date'] = pd.to_datetime(df['Order Date'],format = "%d-%m-%Y",errors = 'coerce').dt.date

df['Ship Date'] = pd.to_datetime(df['Ship Date'],format = "%d-%m-%Y",errors = 'coerce').dt.date

conn = mysql.connector.connect(host= "localhost",
    user= "root",
    password= os.getenv("DB_PASSWORD"),
    database= "global_superstore"
)
cur = conn.cursor()
try:

    customers = df[["Customer ID","Customer Name","Segment"]].drop_duplicates(subset=["Customer ID"])

    customers_data = [
        tuple(None if pd.isna(x)else x for x in row)
        for row in customers.itertuples(index=False, name=None)

    ]

    cur.executemany("""Insert Ignore into customers(customer_id, customer_name, segment) values (%s, %s, %s)""", customers_data)

    products = df[
        ["Product ID","Product Name","Category","Sub-Category"]
    ].drop_duplicates(subset=["Product ID","Product Name"]
    )

    product_data = [
        tuple(None if pd.isna(x) else x for x in row)
        for row in products.itertuples(index = False,name = None)
    ]

    cur.executemany("""
        INSERT IGNORE INTO products
        (product_id, product_name, category, sub_category)
        VALUES (%s, %s, %s, %s)
    """, product_data
    )

    conn.commit()

    cur.execute(""" Select product_id, product_name, product_key from products""")

    product_map = {
        (pid,pname) : key
        for pid, pname,key in cur.fetchall()
    }

    df["Product Key"] = [
        product_map[(pid,pname)]
        for(pid,pname) in zip(
            df["Product ID"] , df["Product Name"]
        )
    ]

    order_columns = [
        "Row ID", "Order ID", "Order Date",
        "Ship Date", "Ship Mode", "Customer ID",
        "Product Key", "City", "State", "Country",
        "Postal Code", "Market", "Region", "Sales",
        "Quantity", "Discount", "Profit",
        "Shipping Cost", "Order Priority"
    ]
    orders = df[order_columns].copy()

    orders["Postal Code"] = orders["Postal Code"].apply(lambda x: str(int(x)) if pd.notna(x) else None)
    orders = orders.astype(object).where(pd.notna(orders),None)

    order_data = list(orders.itertuples(index=False, name=None))

    query = """
    Insert Ignore into orders(
        row_id, order_id, order_date, ship_date,
        ship_mode, customer_id, product_key,
        city, state, country, postal_code,
        market, region, sales, quantity,
        discount, profit, shipping_cost,
        order_priority
    ) values(
        %s, %s, %s, %s, %s, %s, %s, %s, %s,
        %s, %s, %s, %s, %s, %s, %s, %s, %s,%s
        )

    """
    for i in range(0,len(order_data),1000):
        batch = order_data[i:i+1000]
        cur.executemany(query,batch)
        conn.commit()
        
    print("CSV imported successfully!")

except Exception as e:
    conn.rollback()
    print("Error: ",e)

finally:
    cur.close()
    conn.close()