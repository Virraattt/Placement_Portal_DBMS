import os
from placement.db import Database

def alter_tables():
    conn = Database.get_connection()
    cursor = conn.cursor()

    queries = [
        "ALTER TABLE skills ADD COLUMN category VARCHAR(50);",
        
        "ALTER TABLE internships ADD COLUMN title VARCHAR(100);",
        "ALTER TABLE internships ADD COLUMN start_date DATE;",
        "ALTER TABLE internships ADD COLUMN end_date DATE;",
        "ALTER TABLE internships ADD COLUMN status VARCHAR(30) DEFAULT 'Ongoing';",
        "ALTER TABLE internships ADD COLUMN description TEXT;",
        
        "ALTER TABLE placement_status ADD COLUMN interview_round VARCHAR(100);",
        "ALTER TABLE placement_status ADD COLUMN interview_date DATE;",
        "ALTER TABLE placement_status ADD COLUMN current_status VARCHAR(30);",
        "ALTER TABLE placement_status ADD COLUMN feedback TEXT;"
    ]

    for q in queries:
        try:
            cursor.execute(q)
            print(f"Executed: {q}")
        except Exception as e:
            print(f"Skipping {q} (maybe already applied): {e}")

    conn.commit()
    cursor.close()
    conn.close()
    print("Schema altered successfully!")

if __name__ == '__main__':
    alter_tables()
