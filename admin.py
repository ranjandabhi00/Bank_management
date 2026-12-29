import sqlite3


ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


def admin_login():

    username = input("Enter Admin Username: ")
    password = input("Enter Admin Password: ")

    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        print("\nAdmin Login Successful")
        admin_menu()
    else:
        print("Invalid Admin Credentials")


def view_all_customers():

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM customers")

    records = cursor.fetchall()

    conn.close()

    print("\n========== CUSTOMER LIST ==========")

    if len(records) == 0:
        print("No Customers Found")
        return

    print("\nAccount No\tName\t\tBalance")

    for row in records:
        print(f"{row[0]}\t\t{row[1]}\t\t₹{row[4]}")


def search_customer():

    name = input("Enter Customer Name: ")

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT account_no, name, balance FROM customers WHERE name LIKE ?",
        ('%' + name + '%',)
    )

    records = cursor.fetchall()

    conn.close()

    print("\n===== SEARCH RESULT =====")

    if len(records) == 0:
        print("Customer Not Found")

    else:

        for row in records:

            print("Account No :", row[0])
            print("Name       :", row[1])
            print("Balance    : ₹", row[2])
            print("-" * 30)
def delete_customer():

    account_no = int(input("Enter Account Number To Delete: "))

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM customers WHERE account_no=?",
        (account_no,)
    )

    cursor.execute(
        "DELETE FROM transactions WHERE account_no=?",
        (account_no,)
    )

    conn.commit()
    conn.close()

    print("Customer Deleted Successfully")


def total_bank_balance():

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute("SELECT SUM(balance) FROM customers")

    total = cursor.fetchone()[0]

    conn.close()

    if total is None:
        total = 0

    print("\nTotal Bank Balance = ₹", total)

def dashboard():

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM customers")
    total_customers = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(balance) FROM customers")
    total_balance = cursor.fetchone()[0]

    if total_balance is None:
        total_balance = 0

    conn.close()

    print("\n===== BANK DASHBOARD =====")
    print("Total Customers :", total_customers)
    print("Total Bank Balance : ₹", total_balance)
def admin_menu():

    while True:

        print("\n===== ADMIN PANEL =====")
        print("1. Dashboard")
        print("2. View All Customers")
        print("3. Search Customer By Name")
        print("4. Delete Customer")
        print("5. Total Bank Balance")
        print("6. Export Customer Report")
        print("7. Logout")

        choice = input("Enter Choice: ")

        if choice == "1":
            dashboard()

        elif choice == "2":
            view_all_customers()

        elif choice == "3":
            search_customer()

        elif choice == "4":
            delete_customer()

        elif choice == "5":
            total_bank_balance()

        elif choice == "6":

            export_customer_report()

        elif choice == "7":

            print("Admin Logged Out")
            break

        else:
            print("Invalid Choice")
def export_customer_report():

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT account_no,name,balance FROM customers"
    )

    records = cursor.fetchall()

    conn.close()

    file = open("customer_report.txt", "w", encoding="utf-8")

    file.write("===== CUSTOMER REPORT =====\n\n")

    for row in records:

        file.write(f"Account No : {row[0]}\n")
        file.write(f"Name       : {row[1]}\n")
        file.write(f"Balance    : ₹{row[2]}\n")
        file.write("-" * 30 + "\n")

    file.close()

    print("Report Exported Successfully")
    print("File Name : customer_report.txt")