import sqlite3
from datetime import datetime


def deposit(account_no, amount):

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE customers SET balance = balance + ? WHERE account_no=?",
        (amount, account_no)
    )

    current_time = datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")

    cursor.execute(
        "INSERT INTO transactions(account_no,type,amount,date_time) VALUES(?,?,?,?)",
        (account_no, "Deposit", amount, current_time)
    )

    conn.commit()
    conn.close()

    print("Amount Deposited Successfully")

def withdraw(account_no, amount):

    # --------------------------------
    # AMOUNT VALIDATION
    # --------------------------------

    if amount <= 0:

        print("Withdrawal amount must be greater than ₹0.")
        return


    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()


    # --------------------------------
    # GET CURRENT BALANCE
    # --------------------------------

    cursor.execute(
        "SELECT balance FROM customers WHERE account_no=?",
        (account_no,)
    )

    result = cursor.fetchone()


    # Account not found
    if result is None:

        print("Account Not Found")

        conn.close()

        return


    balance = result[0]


    # --------------------------------
    # ZERO BALANCE CHECK
    # --------------------------------

    if balance <= 0:

        print("\n================================")
        print("       WITHDRAWAL FAILED")
        print("================================")
        print("Your current balance is ₹0.")
        print("You cannot withdraw any amount.")
        print("Please deposit money first.")
        print("================================")

        conn.close()

        return


    # --------------------------------
    # INSUFFICIENT BALANCE CHECK
    # --------------------------------

    if amount > balance:

        print("\n================================")
        print("       WITHDRAWAL FAILED")
        print("================================")
        print("Requested Amount : ₹", amount)
        print("Available Balance: ₹", balance)
        print("Insufficient Balance")
        print("================================")

        conn.close()

        return


    # --------------------------------
    # WITHDRAW MONEY
    # --------------------------------

    new_balance = balance - amount

    cursor.execute(
        """
        UPDATE customers
        SET balance = balance - ?
        WHERE account_no=?
        """,
        (
            amount,
            account_no
        )
    )


    # --------------------------------
    # TRANSACTION DATE & TIME
    # --------------------------------

    current_time = datetime.now().strftime(
        "%d-%m-%Y %I:%M:%S %p"
    )


    # --------------------------------
    # SAVE TRANSACTION
    # --------------------------------

    cursor.execute(
        """
        INSERT INTO transactions
        (account_no, type, amount, date_time)
        VALUES (?, ?, ?, ?)
        """,
        (
            account_no,
            "Withdraw",
            amount,
            current_time
        )
    )


    conn.commit()
    conn.close()


    # --------------------------------
    # SUCCESS MESSAGE
    # --------------------------------

    print("\n================================")
    print("       WITHDRAWAL SUCCESSFUL")
    print("================================")
    print("Withdrawn Amount  : ₹", amount)
    print("Previous Balance  : ₹", balance)
    print("Remaining Balance : ₹", new_balance)
    print("Date & Time       :", current_time)
    print("================================")

def transfer(sender_account, receiver_account, amount):

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT balance FROM customers WHERE account_no=?",
        (sender_account,)
    )

    sender = cursor.fetchone()

    if sender is None:
        print("Sender Account Not Found")
        conn.close()
        return

    if sender[0] < amount:
        print("Insufficient Balance")
        conn.close()
        return

    cursor.execute(
        "SELECT * FROM customers WHERE account_no=?",
        (receiver_account,)
    )

    receiver = cursor.fetchone()

    if receiver is None:
        print("Receiver Account Not Found")
        conn.close()
        return

    cursor.execute(
        "UPDATE customers SET balance = balance - ? WHERE account_no=?",
        (amount, sender_account)
    )

    cursor.execute(
        "UPDATE customers SET balance = balance + ? WHERE account_no=?",
        (amount, receiver_account)
    )

    current_time = datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")

    cursor.execute(
        "INSERT INTO transactions(account_no,type,amount,date_time) VALUES(?,?,?,?)",
        (sender_account, "Transfer Sent", amount, current_time)
    )

    cursor.execute(
        "INSERT INTO transactions(account_no,type,amount,date_time) VALUES(?,?,?,?)",
        (receiver_account, "Transfer Received", amount, current_time)
    )

    conn.commit()
    conn.close()

    print("Transfer Successful")


def check_balance(account_no):

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT balance FROM customers WHERE account_no=?",
        (account_no,)
    )

    result = cursor.fetchone()

    conn.close()

    if result:
        return result[0]

    return 0


def transaction_history(account_no):

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT type, amount, date_time FROM transactions WHERE account_no=?",
        (account_no,)
    )

    records = cursor.fetchall()

    conn.close()

    print("\n===== TRANSACTION HISTORY =====")

    if len(records) == 0:
        print("No Transactions Found")
        return

    for row in records:
        print("Type :", row[0])
        print("Amount : ₹", row[1])
        print("Date & Time :", row[2])
        print("-" * 40)
def mini_statement(account_no):

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT type, amount, date_time
        FROM transactions
        WHERE account_no=?
        ORDER BY id DESC
        LIMIT 5
        """,
        (account_no,)
    )

    records = cursor.fetchall()

    conn.close()

    print("\n===== MINI STATEMENT =====")

    if len(records) == 0:
        print("No Transactions Found")
        return

    for row in records:

        print("Type :", row[0])
        print("Amount : ₹", row[1])
        print("Date :", row[2])
        print("-" * 40)