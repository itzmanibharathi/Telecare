from tabulate import tabulate
import sqlite3

conn = sqlite3.connect("call_center.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM customers limit 10")
rows = cursor.fetchall()

print(tabulate(rows, headers=["ID","Name","Email","Phone","Location","Product","Issue","Status","Last Call"], tablefmt="grid"))

conn.close()