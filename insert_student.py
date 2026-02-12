import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="162803",
    database="placement_system"
)

cur = conn.cursor()

cur.execute(
    "INSERT INTO students (name, dept, cgpa, email) VALUES (%s,%s,%s,%s)",
    ("Virat", "CSE", 8.4, "virat@gmail.com")
)

conn.commit()
print("Student inserted successfully")

conn.close()
