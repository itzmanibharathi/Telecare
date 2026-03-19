import sqlite3
conn = sqlite3.connect("call_center.db")
c = conn.cursor()
c.execute("SELECT * FROM customers WHERE customer_id='k7asup'")
print(c.fetchone())