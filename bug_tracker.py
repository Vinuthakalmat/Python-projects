"""Bug Tracker: a menu-based app using Python and MySQL."""
from getpass import getpass

import mysql.connector

SEVERITIES = ["Low", "Medium", "High", "Critical"]
STATUSES = ["Open", "In Progress", "Fixed", "Closed"]


def connect():
    db = mysql.connector.connect(
        host="localhost", user="root", password=getpass("MySQL password: ")
    )
    cur = db.cursor()
    cur.execute("CREATE DATABASE IF NOT EXISTS bug_tracker")
    cur.execute("USE bug_tracker")
    cur.execute(
        """CREATE TABLE IF NOT EXISTS bugs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            module VARCHAR(50) NOT NULL,
            severity ENUM('Low','Medium','High','Critical') NOT NULL,
            status ENUM('Open','In Progress','Fixed','Closed') NOT NULL DEFAULT 'Open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )"""
    )
    return db, cur


def ask(prompt):
    while True:
        value = input(f"{prompt}: ").strip()
        if value:
            return value
        print("This cannot be empty.")


def choose(label, options):
    for number, option in enumerate(options, 1):
        print(f"  {number}. {option}")
    while True:
        pick = input(f"Choose {label}: ").strip()
        if pick in [str(n) for n in range(1, len(options) + 1)]:
            return options[int(pick) - 1]
        print("Invalid choice.")


def add_bug(db, cur):
    values = (ask("Title"), ask("Module"), choose("severity", SEVERITIES))
    # %s placeholders protect against SQL injection
    cur.execute(
        "INSERT INTO bugs (title, module, severity) VALUES (%s, %s, %s)", values
    )
    db.commit()
    print(f"Bug #{cur.lastrowid} added.")


def list_bugs(cur):
    cur.execute("SELECT id, title, module, severity, status FROM bugs ORDER BY id")
    rows = cur.fetchall()
    for bug_id, title, module, severity, status in rows:
        print(f"#{bug_id} | {title} | {module} | {severity} | {status}")
    if not rows:
        print("No bugs yet.")


def update_status(db, cur):
    bug_id = ask("Bug ID")
    if not bug_id.isdigit():
        print("ID must be a number.")
        return
    cur.execute("SELECT id FROM bugs WHERE id = %s", (bug_id,))
    if not cur.fetchone():
        print("Bug not found.")
        return
    status = choose("status", STATUSES)
    cur.execute("UPDATE bugs SET status = %s WHERE id = %s", (status, bug_id))
    db.commit()
    print("Status updated.")


def report(cur):
    print("\nUnresolved bugs by module:")
    cur.execute(
        """SELECT module, COUNT(*) AS total,
                  SUM(severity IN ('High','Critical')) AS serious
           FROM bugs
           WHERE status IN ('Open','In Progress')
           GROUP BY module
           ORDER BY serious DESC, total DESC"""
    )
    rows = cur.fetchall()
    for module, total, serious in rows:
        print(f"{module}: {total} unresolved, {serious} high/critical")
    if not rows:
        print("Nothing unresolved.")


def main():
    db, cur = connect()
    while True:
        print("\n1. Add bug  2. List bugs  3. Update status  4. Report  5. Exit")
        option = input("Option: ").strip()
        if option == "1":
            add_bug(db, cur)
        elif option == "2":
            list_bugs(cur)
        elif option == "3":
            update_status(db, cur)
        elif option == "4":
            report(cur)
        elif option == "5":
            break
        else:
            print("Invalid option.")
    db.close()


if __name__ == "__main__":
    main()