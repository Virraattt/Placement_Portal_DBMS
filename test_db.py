import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="162803",
    database="placement_system"
)

if conn.is_connected():
    print("Connected to MySQL successfully!")

conn.close()
