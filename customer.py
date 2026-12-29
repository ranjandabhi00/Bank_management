import sqlite3
import random
import re
from transactions import *


# ==========================================
# GENERATE ACCOUNT NUMBER
# ==========================================

def generate_account():
    while True:
        account_no = random.randint(10000, 99999)

        conn = sqlite3.connect("bank.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT account_no FROM customers WHERE account_no=?",
            (account_no,)
        )

        result = cursor.fetchone()

        conn.close()

        if result is None:
            return account_no


# ==========================================
# PASSWORD VALIDATION
# ==========================================

def validate_password(password):

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."

    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."

    if not re.search(r"[0-9]", password):
        return False, "Password must contain at least one number."

    if not re.search(r"[^A-Za-z0-9]", password):
        return False, "Password must contain at least one special character."

    return True, "Valid Password"


# ==========================================
# PIN VALIDATION
# ==========================================

def validate_pin(pin):

    # Check exactly 4 digits
    if not re.fullmatch(r"\d{4}", pin):
        return False, "PIN must contain exactly 4 digits."

    # Reject 0000
    if pin == "0000":
        return False, "PIN cannot be 0000."

    # Reject 1111, 2222, etc.
    if len(set(pin)) == 1:
        return False, "PIN cannot contain the same digit four times."

    # Reject 1234
    if pin == "1234":
        return False, "PIN cannot be 1234."

    # Reject 4321
    if pin == "4321":
        return False, "PIN cannot be 4321."

    return True, "Valid PIN"


# ==========================================
# CREATE ACCOUNT
# ==========================================

def create_account():

    print("\n========== CREATE CUSTOMER ACCOUNT ==========")

    # -----------------------------
    # NAME
    # -----------------------------

    while True:

        name = input("Enter Name: ").strip()

        if name == "":
            print("Name cannot be empty.")
            continue

        if not re.fullmatch(r"[A-Za-z ]+", name):
            print("Name should contain only letters and spaces.")
            continue

        break

    # -----------------------------
    # PASSWORD
    # -----------------------------

    while True:

        password = input("Create Password: ")

        valid, message = validate_password(password)

        if valid:
            break

        print("Invalid Password:", message)

        print("\nPassword must contain:")
        print("- Minimum 8 characters")
        print("- At least 1 uppercase letter")
        print("- At least 1 lowercase letter")
        print("- At least 1 number")
        print("- At least 1 special character")

    # -----------------------------
    # CONFIRM PASSWORD
    # -----------------------------

    while True:

        confirm_password = input("Confirm Password: ")

        if password != confirm_password:
            print("Passwords do not match.")
        else:
            break

    # -----------------------------
    # PIN
    # -----------------------------

    while True:

        pin = input("Create 4-Digit PIN: ")

        valid, message = validate_pin(pin)

        if valid:
            break

        print("Invalid PIN:", message)

    # -----------------------------
    # CONFIRM PIN
    # -----------------------------

    while True:

        confirm_pin = input("Confirm 4-Digit PIN: ")

        if pin != confirm_pin:
            print("PINs do not match.")
        else:
            break

    # -----------------------------
    # OPENING BALANCE
    # -----------------------------

    while True:

        try:

            opening_balance = float(
                input("Opening Balance: ")
            )

            if opening_balance < 0:
                print("Opening balance cannot be negative.")
                continue

            break

        except ValueError:

            print("Please enter a valid amount.")

    # -----------------------------
    # GENERATE ACCOUNT NUMBER
    # -----------------------------

    account_no = generate_account()

    # -----------------------------
    # INSERT INTO DATABASE
    # -----------------------------

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO customers
        (account_no, name, password, pin, balance)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            account_no,
            name,
            password,
            pin,
            opening_balance
        )
    )

    conn.commit()
    conn.close()

    # -----------------------------
    # SUCCESS MESSAGE
    # -----------------------------

    print("\n====================================")
    print("     ACCOUNT CREATED SUCCESSFULLY")
    print("====================================")
    print("Your Account Number :", account_no)
    print("Your Name            :", name)
    print("Opening Balance      : ₹", opening_balance)
    print("====================================")

    print("\nIMPORTANT:")
    print("Please remember your Account Number.")
    print("Do not share your Password or PIN.")


# ==========================================
# ACCOUNT DETAILS
# ==========================================

def account_details(account_no):

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT account_no, name, balance
        FROM customers
        WHERE account_no=?
        """,
        (account_no,)
    )

    record = cursor.fetchone()

    conn.close()

    if record:

        print("\n===== ACCOUNT DETAILS =====")

        print("Account Number :", record[0])
        print("Customer Name  :", record[1])
        print("Balance        : ₹", record[2])

    else:

        print("Account Not Found")


# ==========================================
# CUSTOMER LOGIN
# ==========================================

def login():

    print("\n========== CUSTOMER LOGIN ==========")

    # Account number
    while True:

        account_input = input("Enter Account Number: ")

        if not account_input.isdigit():

            print("Account number must contain only numbers.")
            continue

        account_no = int(account_input)

        if account_no < 10000 or account_no > 99999:

            print("Account number must contain 5 digits.")
            continue

        break

    # Password
    password = input("Enter Password: ")

    # PIN
    while True:

        pin = input("Enter PIN: ")

        if not pin.isdigit() or len(pin) != 4:

            print("PIN must contain exactly 4 digits.")
            continue

        break

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM customers
        WHERE account_no=?
        AND password=?
        AND pin=?
        """,
        (
            account_no,
            password,
            pin
        )
    )

    user = cursor.fetchone()

    conn.close()

    if user:

        print("\nLogin Successful")

        customer_menu(account_no)

    else:

        print("Invalid Account Number, Password or PIN")


# ==========================================
# CUSTOMER MENU
# ==========================================

def customer_menu(account_no):

    while True:

        print("\n================================")
        print("       CUSTOMER MENU")
        print("================================")

        print("1. Account Details")
        print("2. Check Balance")
        print("3. Deposit")
        print("4. Withdraw")
        print("5. Transfer Money")
        print("6. Transaction History")
        print("7. Mini Statement")
        print("8. Loan EMI Calculator")
        print("9. Update Profile")
        print("10. Logout")

        choice = input("Enter Choice: ")

        if choice == "1":

            account_details(account_no)

        elif choice == "2":

            balance = check_balance(account_no)

            print("Current Balance = ₹", balance)

        elif choice == "3":

            try:

                amount = float(
                    input("Enter Amount: ")
                )

                if amount <= 0:

                    print("Amount must be greater than 0.")

                else:

                    deposit(account_no, amount)

            except ValueError:

                print("Please enter a valid amount.")

        elif choice == "4":

            try:

                amount = float(
                    input("Enter Amount: ")
                )

                if amount <= 0:

                    print("Amount must be greater than 0.")

                else:

                    withdraw(account_no, amount)

            except ValueError:

                print("Please enter a valid amount.")

        elif choice == "5":

            try:

                receiver = int(
                    input("Receiver Account Number: ")
                )

                amount = float(
                    input("Enter Amount: ")
                )

                if amount <= 0:

                    print("Amount must be greater than 0.")

                elif receiver == account_no:

                    print("You cannot transfer money to your own account.")

                else:

                    transfer(
                        account_no,
                        receiver,
                        amount
                    )

            except ValueError:

                print("Please enter valid details.")

        elif choice == "6":

            transaction_history(account_no)

        elif choice == "7":

            mini_statement(account_no)

        elif choice == "8":

            emi_calculator()

        elif choice == "9":

            update_profile(account_no)

        elif choice == "10":

            print("Logged Out Successfully")
            break

        else:

            print("Invalid Choice")


# ==========================================
# INTEREST CALCULATOR
# ==========================================

def interest_calculator(account_no):

    balance = check_balance(account_no)

    rate = float(
        input("Enter Interest Rate (%): ")
    )

    interest = (balance * rate) / 100

    print("\n===== INTEREST CALCULATOR =====")

    print("Current Balance : ₹", balance)
    print("Interest Rate   :", rate, "%")
    print("Interest Amount : ₹", interest)


# ==========================================
# FD CALCULATOR
# ==========================================

def fd_calculator():

    principal = float(
        input("Enter FD Amount: ")
    )

    rate = float(
        input("Enter Interest Rate (%): ")
    )

    years = int(
        input("Enter Time (Years): ")
    )

    maturity_amount = principal * (
        (1 + rate / 100) ** years
    )

    print("\n===== FD CALCULATOR =====")

    print("Principal Amount :", principal)
    print("Interest Rate    :", rate, "%")
    print("Years            :", years)
    print(
        "Maturity Amount  : ₹",
        round(maturity_amount, 2)
    )


# ==========================================
# EMI CALCULATOR
# ==========================================

def emi_calculator():

    principal = float(
        input("Enter Loan Amount: ")
    )

    rate = float(
        input("Enter Annual Interest Rate (%): ")
    )

    years = int(
        input("Enter Loan Duration (Years): ")
    )

    monthly_rate = rate / (12 * 100)

    months = years * 12

    if monthly_rate == 0:

        emi = principal / months

    else:

        emi = (
            principal
            * monthly_rate
            * ((1 + monthly_rate) ** months)
        ) / (
            ((1 + monthly_rate) ** months) - 1
        )

    print("\n===== LOAN EMI CALCULATOR =====")

    print("Loan Amount   :", principal)
    print("Interest Rate :", rate, "%")
    print("Duration      :", years, "Years")
    print("Monthly EMI   : ₹", round(emi, 2))


# ==========================================
# UPDATE PROFILE
# ==========================================

def update_profile(account_no):

    print("\n===== UPDATE PROFILE =====")

    # -----------------------------
    # NAME
    # -----------------------------

    while True:

        new_name = input("Enter New Name: ").strip()

        if new_name == "":
            print("Name cannot be empty.")
            continue

        if not re.fullmatch(r"[A-Za-z ]+", new_name):
            print("Name should contain only letters and spaces.")
            continue

        break

    # -----------------------------
    # PASSWORD
    # -----------------------------

    while True:

        new_password = input("Enter New Password: ")

        valid, message = validate_password(new_password)

        if valid:
            break

        print("Invalid Password:", message)

    # -----------------------------
    # CONFIRM PASSWORD
    # -----------------------------

    while True:

        confirm_password = input(
            "Confirm New Password: "
        )

        if new_password != confirm_password:

            print("Passwords do not match.")

        else:

            break

    # -----------------------------
    # PIN
    # -----------------------------

    while True:

        new_pin = input("Enter New 4-Digit PIN: ")

        valid, message = validate_pin(new_pin)

        if valid:
            break

        print("Invalid PIN:", message)

    # -----------------------------
    # CONFIRM PIN
    # -----------------------------

    while True:

        confirm_pin = input(
            "Confirm New 4-Digit PIN: "
        )

        if new_pin != confirm_pin:

            print("PINs do not match.")

        else:

            break

    # -----------------------------
    # UPDATE DATABASE
    # -----------------------------

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE customers
        SET name=?, password=?, pin=?
        WHERE account_no=?
        """,
        (
            new_name,
            new_password,
            new_pin,
            account_no
        )
    )

    conn.commit()
    conn.close()

    print("\nProfile Updated Successfully")