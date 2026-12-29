from tkinter import *
from tkinter import messagebox, ttk
import sqlite3
import random
import re

from database import create_tables, get_connection
from transactions import deposit, withdraw, check_balance, transfer
from admin import ADMIN_USERNAME, ADMIN_PASSWORD


# ------------------------
# MAIN WINDOW
# ------------------------

root = Tk()
root.title("Bank Management System")
root.geometry("700x500")
root.config(bg="#EAF4FF")

current_account = None


# ------------------------
# CLEAR SCREEN
# ------------------------

def clear_screen():
    for widget in root.winfo_children():
        widget.destroy()


# ------------------------
# CREATE ACCOUNT
# ------------------------

def create_account_screen():

    clear_screen()

    Label(
        root,
        text="CREATE ACCOUNT",
        font=("Segoe UI", 20, "bold"),
        bg="#EAF4FF",
        fg="#003366"
    ).pack(pady=20)

    Label(
        root,
        text="Customer Name",
        bg="#EAF4FF"
    ).pack()

    name_entry = Entry(root, width=30)
    name_entry.pack(pady=5)

    Label(
        root,
        text="Password",
        bg="#EAF4FF"
    ).pack()

    password_entry = Entry(
        root,
        show="*",
        width=30
    )
    password_entry.pack(pady=5)

    Label(
        root,
        text="Password must contain 8+ characters, uppercase, lowercase, number and special character",
        bg="#EAF4FF",
        fg="#555555",
        font=("Segoe UI", 8)
    ).pack()

    Label(
        root,
        text="4 Digit PIN",
        bg="#EAF4FF"
    ).pack(pady=(10, 0))

    pin_entry = Entry(
        root,
        show="*",
        width=30
    )
    pin_entry.pack(pady=5)

    Label(
        root,
        text="PIN must contain exactly 4 digits",
        bg="#EAF4FF",
        fg="#555555",
        font=("Segoe UI", 8)
    ).pack()

    Label(
        root,
        text="Opening Balance",
        bg="#EAF4FF"
    ).pack(pady=(10, 0))

    balance_entry = Entry(
        root,
        width=30
    )
    balance_entry.pack(pady=5)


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

        return True, ""


    # ==========================================
    # PIN VALIDATION
    # ==========================================

    def validate_pin(pin):

        # Exactly 4 digits
        if not re.fullmatch(r"\d{4}", pin):
            return False, "PIN must contain exactly 4 digits."

        # Cannot be 0000
        if pin == "0000":
            return False, "PIN cannot be 0000."

        # Cannot be 1111, 2222, 3333 etc.
        if len(set(pin)) == 1:
            return False, "PIN cannot contain the same digit four times."

        # Cannot be 1234
        if pin == "1234":
            return False, "PIN cannot be 1234."

        # Cannot be 4321
        if pin == "4321":
            return False, "PIN cannot be 4321."

        return True, ""


    # ==========================================
    # SAVE ACCOUNT
    # ==========================================

    def save_account():

        name = name_entry.get().strip()
        password = password_entry.get()
        pin = pin_entry.get()
        balance = balance_entry.get().strip()


        # ======================================
        # NAME VALIDATION
        # ======================================

        if name == "":
            messagebox.showerror(
                "Invalid Name",
                "Customer name cannot be empty."
            )
            name_entry.focus()
            return

        if not re.fullmatch(r"[A-Za-z ]+", name):
            messagebox.showerror(
                "Invalid Name",
                "Customer name should contain only letters and spaces."
            )
            name_entry.focus()
            return


        # ======================================
        # PASSWORD VALIDATION
        # ======================================

        valid, message = validate_password(password)

        if not valid:

            messagebox.showerror(
                "Invalid Password",
                message
                + "\n\nPassword must contain:"
                + "\n• Minimum 8 characters"
                + "\n• At least 1 uppercase letter"
                + "\n• At least 1 lowercase letter"
                + "\n• At least 1 number"
                + "\n• At least 1 special character"
            )

            password_entry.focus()
            return


        # ======================================
        # PIN VALIDATION
        # ======================================

        valid, message = validate_pin(pin)

        if not valid:

            messagebox.showerror(
                "Invalid PIN",
                message
            )

            pin_entry.focus()
            return


        # ======================================
        # BALANCE VALIDATION
        # ======================================

        try:

            opening_balance = float(balance)

            if opening_balance < 0:

                messagebox.showerror(
                    "Invalid Balance",
                    "Opening balance cannot be negative."
                )

                balance_entry.focus()
                return

        except ValueError:

            messagebox.showerror(
                "Invalid Balance",
                "Please enter a valid numeric amount."
            )

            balance_entry.focus()
            return


        # ======================================
        # GENERATE UNIQUE ACCOUNT NUMBER
        # ======================================

        conn = get_connection()
        cursor = conn.cursor()
        

        while True:

            account_no = random.randint(10000, 99999)

            cursor.execute(
                "SELECT account_no FROM customers WHERE account_no=?",
                (account_no,)
            )

            existing_account = cursor.fetchone()

            if existing_account is None:
                break


        # ======================================
        # INSERT ACCOUNT
        # ======================================

        try:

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

            messagebox.showinfo(
                "Account Created",
                f"Account Created Successfully!\n\n"
                f"Customer Name : {name}\n"
                f"Account Number : {account_no}\n"
                f"Opening Balance : ₹{opening_balance:.2f}\n\n"
                f"Please remember your Account Number."
            )

            home_screen()

        except Exception as e:

            conn.rollback()

            messagebox.showerror(
                "Database Error",
                str(e)
            )

        finally:

            conn.close()


    # ==========================================
    # CREATE ACCOUNT BUTTON
    # ==========================================

    Button(
        root,
        text="Create Account",
        bg="#0A66C2",
        fg="white",
        width=20,
        command=save_account
    ).pack(pady=20)


    # ==========================================
    # BACK BUTTON
    # ==========================================

    Button(
        root,
        text="Back",
        width=20,
        command=home_screen
    ).pack()



# ------------------------
# CUSTOMER LOGIN
# ------------------------

def customer_login_screen():

    clear_screen()

    Label(
        root,
        text="CUSTOMER LOGIN",
        font=("Segoe UI", 20, "bold"),
        bg="#EAF4FF",
        fg="#003366"
    ).pack(pady=20)

    Label(root, text="Account Number", bg="#EAF4FF").pack()
    account_entry = Entry(root, width=30)
    account_entry.pack(pady=5)

    Label(root, text="Password", bg="#EAF4FF").pack()
    password_entry = Entry(root, show="*", width=30)
    password_entry.pack(pady=5)

    Label(root, text="PIN", bg="#EAF4FF").pack()
    pin_entry = Entry(root, show="*", width=30)
    pin_entry.pack(pady=5)

    def login():

        global current_account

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
                account_entry.get(),
                password_entry.get(),
                pin_entry.get()
            )
        )

        user = cursor.fetchone()

        conn.close()

        if user:

            current_account = user[0]

            messagebox.showinfo(
                "Success",
                "Login Successful"
            )

            customer_dashboard()

        else:

            messagebox.showerror(
                "Error",
                "Invalid Credentials"
            )

    Button(
        root,
        text="Login",
        bg="green",
        fg="white",
        width=20,
        command=login
    ).pack(pady=20)

    Button(
        root,
        text="Back",
        width=20,
        command=home_screen
    ).pack()


# ------------------------
# CUSTOMER DASHBOARD
# ------------------------

def customer_dashboard():

    clear_screen()

    Label(
        root,
        text=f"Welcome Account : {current_account}",
        font=("Segoe UI", 18, "bold"),
        bg="#EAF4FF",
        fg="#003366"
    ).pack(pady=20)

    Button(
    root,
    text="Account Dashboard",
    width=25,
    command=account_dashboard
).pack(pady=5)

    Button(
        root,
        text="Check Balance",
        width=25,
        command=show_balance
    ).pack(pady=5)

    Button(
        root,
        text="Deposit",
        width=25,
        command=deposit_screen
    ).pack(pady=5)

    Button(
        root,
        text="Withdraw",
        width=25,
        command=withdraw_screen
    ).pack(pady=5)

    Button(
        root,
        text="Transfer Money",
        width=25,
        command=transfer_screen
    ).pack(pady=5)

    Button(
        root,
        text="Transaction History",
        width=25,
        command=history_screen
    ).pack(pady=5)

    Button(
        root,
        text="Mini Statement",
        width=25,
        command=mini_statement_screen
    ).pack(pady=5)

    Button(
        root,
        text="EMI Calculator",
        width=25,
        command=emi_screen
    ).pack(pady=5)

    Button(
        root,
        text="Account Details",
        width=25,
        command=account_details_screen
    ).pack(pady=5)

    Button(
        root,
        text="Update Profile",
        width=25,
        command=update_profile_screen
    ).pack(pady=5)

    Button(
        root,
        text="Logout",
        width=25,
        command=home_screen
    ).pack(pady=20)


def history_screen():

    win = Toplevel(root)

    win.title("Transaction History")
    win.geometry("700x400")

    tree = ttk.Treeview(
        win,
        columns=("Type", "Amount", "Date"),
        show="headings"
    )

    tree.heading("Type", text="Type")
    tree.heading("Amount", text="Amount")
    tree.heading("Date", text="Date & Time")

    tree.pack(fill=BOTH, expand=True)

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT type,amount,date_time
        FROM transactions
        WHERE account_no=?
        """,
        (current_account,)
    )

    rows = cursor.fetchall()

    conn.close()

    for row in rows:
        tree.insert("", END, values=row)
# ------------------------
# BALANCE
# ------------------------

def show_balance():

    balance = check_balance(current_account)

    messagebox.showinfo(
        "Current Balance",
        f"₹ {balance}"
    )


# ------------------------
# DEPOSIT
# ------------------------

def deposit_screen():

    amount = Toplevel(root)

    amount.title("Deposit Money")
    amount.geometry("300x200")

    Label(amount, text="Enter Amount").pack(pady=10)

    amount_entry = Entry(amount)
    amount_entry.pack()

    def save():

        deposit(
            current_account,
            float(amount_entry.get())
        )

        messagebox.showinfo(
            "Success",
            "Amount Deposited"
        )

        amount.destroy()

    Button(
        amount,
        text="Deposit",
        command=save
    ).pack(pady=10)


# ------------------------
# WITHDRAW
# ------------------------

def withdraw_screen():

    amount = Toplevel(root)

    amount.title("Withdraw Money")
    amount.geometry("350x250")

    Label(
        amount,
        text="WITHDRAW MONEY",
        font=("Segoe UI", 16, "bold")
    ).pack(pady=15)

    Label(
        amount,
        text="Enter Amount"
    ).pack(pady=5)

    amount_entry = Entry(amount, width=25)
    amount_entry.pack(pady=5)

    def save():

        # Get entered amount
        try:
            withdraw_amount = float(amount_entry.get())
        except ValueError:
            messagebox.showerror(
                "Error",
                "Please enter a valid amount."
            )
            return

        # Amount must be greater than 0
        if withdraw_amount <= 0:
            messagebox.showerror(
                "Error",
                "Withdrawal amount must be greater than ₹0."
            )
            return

        # Check current balance
        conn = sqlite3.connect("bank.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT balance FROM customers WHERE account_no=?",
            (current_account,)
        )

        result = cursor.fetchone()

        if result is None:
            conn.close()

            messagebox.showerror(
                "Error",
                "Account not found."
            )
            return

        current_balance = float(result[0])

        # If balance is zero
        if current_balance <= 0:
            conn.close()

            messagebox.showerror(
                "Insufficient Balance",
                "Your bank balance is ₹0.\n\n"
                "You cannot withdraw money."
            )
            return

        # If withdrawal amount is greater than balance
        if withdraw_amount > current_balance:
            conn.close()

            messagebox.showerror(
                "Insufficient Balance",
                f"Available Balance : ₹{current_balance:.2f}\n\n"
                f"You cannot withdraw ₹{withdraw_amount:.2f}."
            )
            return

        # Calculate remaining balance
        remaining_balance = current_balance - withdraw_amount

        # Withdraw money
        cursor.execute(
            """
            UPDATE customers
            SET balance = balance - ?
            WHERE account_no=?
            """,
            (withdraw_amount, current_account)
        )

        # Add transaction record
        from datetime import datetime

        current_time = datetime.now().strftime(
            "%d-%m-%Y %I:%M:%S %p"
        )

        cursor.execute(
            """
            INSERT INTO transactions
            (account_no, type, amount, date_time)
            VALUES (?, ?, ?, ?)
            """,
            (
                current_account,
                "Withdraw",
                withdraw_amount,
                current_time
            )
        )

        conn.commit()
        conn.close()

        # Success message
        messagebox.showinfo(
            "Withdrawal Successful",
            f"Amount Withdrawn Successfully!\n\n"
            f"Withdrawn Amount : ₹{withdraw_amount:.2f}\n"
            f"Previous Balance : ₹{current_balance:.2f}\n"
            f"Remaining Balance : ₹{remaining_balance:.2f}\n\n"
            f"Date & Time : {current_time}"
        )

        amount.destroy()

    Button(
        amount,
        text="Withdraw",
        bg="#0A66C2",
        fg="white",
        width=20,
        command=save
    ).pack(pady=15)
def transfer_screen():

    win = Toplevel(root)
    win.title("Transfer Money")
    win.geometry("350x250")

    Label(win, text="Receiver Account Number").pack(pady=5)

    receiver_entry = Entry(win)
    receiver_entry.pack()

    Label(win, text="Amount").pack(pady=5)

    amount_entry = Entry(win)
    amount_entry.pack()

    def transfer_money():

        import sqlite3
        from transactions import transfer

        receiver = int(receiver_entry.get())
        amount = float(amount_entry.get())

        transfer(current_account, receiver, amount)

        messagebox.showinfo(
            "Success",
            "Money Transferred Successfully"
        )

        win.destroy()

    Button(
        win,
        text="Transfer",
        command=transfer_money
    ).pack(pady=15)

def mini_statement_screen():

    win = Toplevel(root)

    win.title("Mini Statement")
    win.geometry("600x300")

    tree = ttk.Treeview(
        win,
        columns=("Type", "Amount", "Date"),
        show="headings"
    )

    tree.heading("Type", text="Type")
    tree.heading("Amount", text="Amount")
    tree.heading("Date", text="Date")

    tree.pack(fill=BOTH, expand=True)

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT type,amount,date_time
        FROM transactions
        WHERE account_no=?
        ORDER BY id DESC
        LIMIT 5
        """,
        (current_account,)
    )

    rows = cursor.fetchall()

    conn.close()

    for row in rows:
        tree.insert("", END, values=row)

def emi_screen():

    win = Toplevel(root)

    win.title("EMI Calculator")
    win.geometry("350x300")

    Label(win,text="Loan Amount").pack()

    loan_entry = Entry(win)
    loan_entry.pack()

    Label(win,text="Interest Rate (%)").pack()

    rate_entry = Entry(win)
    rate_entry.pack()

    Label(win,text="Years").pack()

    year_entry = Entry(win)
    year_entry.pack()

    def calculate():

        principal = float(loan_entry.get())
        rate = float(rate_entry.get())
        years = int(year_entry.get())

        monthly_rate = rate / (12 * 100)
        months = years * 12

        emi = (
            principal
            * monthly_rate
            * ((1 + monthly_rate) ** months)
        ) / (
            ((1 + monthly_rate) ** months) - 1
        )

        messagebox.showinfo(
            "EMI",
            f"Monthly EMI = ₹{round(emi,2)}"
        )

    Button(
        win,
        text="Calculate",
        command=calculate
    ).pack(pady=10)

def account_details_screen():

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT account_no,name,balance
        FROM customers
        WHERE account_no=?
        """,
        (current_account,)
    )

    user = cursor.fetchone()

    conn.close()

    if user:

        messagebox.showinfo(
            "Account Details",
            f"Account No : {user[0]}\n\n"
            f"Name : {user[1]}\n\n"
            f"Balance : ₹{user[2]}"
        )

def update_profile_screen():

    win = Toplevel(root)

    win.title("Update Profile")
    win.geometry("350x250")

    Label(win,text="New Name").pack(pady=5)

    name_entry = Entry(win)
    name_entry.pack()

    Label(win,text="New Password").pack(pady=5)

    password_entry = Entry(win,show="*")
    password_entry.pack()

    def update_data():

        conn = sqlite3.connect("bank.db")
        cursor = conn.cursor()

        cursor.execute(
            """
            UPDATE customers
            SET name=?, password=?
            WHERE account_no=?
            """,
            (
                name_entry.get(),
                password_entry.get(),
                current_account
            )
        )

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Success",
            "Profile Updated Successfully"
        )

        win.destroy()

    Button(
        win,
        text="Update",
        command=update_data
    ).pack(pady=15)

def view_customers():

    win = Toplevel(root)

    win.title("All Customers")
    win.geometry("800x400")

    tree = ttk.Treeview(
        win,
        columns=("Acc","Name","Balance"),
        show="headings"
    )

    tree.heading("Acc",text="Account No")
    tree.heading("Name",text="Customer Name")
    tree.heading("Balance",text="Balance")

    tree.pack(fill=BOTH,expand=True)

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT account_no,name,balance
        FROM customers
        """
    )

    rows = cursor.fetchall()

    conn.close()

    for row in rows:
        tree.insert("",END,values=row)
def search_customer_screen():

    win = Toplevel(root)

    win.title("Search Customer")
    win.geometry("350x250")

    Label(
        win,
        text="Customer Name"
    ).pack(pady=10)

    name_entry = Entry(win)
    name_entry.pack()

    def search():

        conn = sqlite3.connect("bank.db")
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT account_no,name,balance
            FROM customers
            WHERE name LIKE ?
            """,
            ('%' + name_entry.get() + '%',)
        )

        records = cursor.fetchall()

        conn.close()

        if records:

            result = ""

            for row in records:

                result += (
                    f"Account : {row[0]}\n"
                    f"Name : {row[1]}\n"
                    f"Balance : ₹{row[2]}\n\n"
                )

            messagebox.showinfo(
                "Search Result",
                result
            )

        else:

            messagebox.showerror(
                "Error",
                "Customer Not Found"
            )

    Button(
        win,
        text="Search",
        command=search
    ).pack(pady=10)

def delete_customer_screen():

    win = Toplevel(root)

    win.title("Delete Customer")
    win.geometry("350x250")

    Label(
        win,
        text="Account Number"
    ).pack(pady=10)

    acc_entry = Entry(win)
    acc_entry.pack()

    def delete():

        conn = sqlite3.connect("bank.db")
        cursor = conn.cursor()

        cursor.execute(
            """
            DELETE FROM customers
            WHERE account_no=?
            """,
            (acc_entry.get(),)
        )

        cursor.execute(
            """
            DELETE FROM transactions
            WHERE account_no=?
            """,
            (acc_entry.get(),)
        )

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Success",
            "Customer Deleted"
        )

        win.destroy()

    Button(
        win,
        text="Delete",
        command=delete
    ).pack(pady=10)

def show_total_balance():

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT SUM(balance) FROM customers"
    )

    total = cursor.fetchone()[0]

    conn.close()

    if total is None:
        total = 0

    messagebox.showinfo(
        "Total Balance",
        f"₹ {total}"
    )

def export_report():

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT account_no,name,balance
        FROM customers
        """
    )

    records = cursor.fetchall()

    conn.close()

    file = open(
        "customer_report.txt",
        "w",
        encoding="utf-8"
    )

    file.write(
        "===== CUSTOMER REPORT =====\n\n"
    )

    for row in records:

        file.write(
            f"Account No : {row[0]}\n"
        )

        file.write(
            f"Name : {row[1]}\n"
        )

        file.write(
            f"Balance : ₹{row[2]}\n"
        )

        file.write(
            "-" * 30 + "\n"
        )

    file.close()

    messagebox.showinfo(
        "Success",
        "Report Exported Successfully"
    )

def admin_dashboard():

    clear_screen()

    Label(
        root,
        text="ADMIN DASHBOARD",
        font=("Segoe UI",20,"bold"),
        bg="#EAF4FF",
        fg="#003366"
    ).pack(pady=20)

    Button(
        root,
        text="View All Customers",
        width=25,
        command=view_customers
    ).pack(pady=5)

    Button(
        root,
        text="Search Customer",
        width=25,
        command=search_customer_screen
    ).pack(pady=5)

    Button(
        root,
        text="Delete Customer",
        width=25,
        command=delete_customer_screen
    ).pack(pady=5)

    Button(
        root,
        text="Total Bank Balance",
        width=25,
        command=show_total_balance
    ).pack(pady=5)

    Button(
        root,
        text="Export Report",
        width=25,
        command=export_report
    ).pack(pady=5)

    Button(
        root,
        text="Logout",
        width=25,
        command=home_screen
    ).pack(pady=20)

def admin_login_screen():

    clear_screen()

    Label(
        root,
        text="ADMIN LOGIN",
        font=("Segoe UI",20,"bold"),
        bg="#EAF4FF",
        fg="#003366"
    ).pack(pady=20)

    Label(root,text="Username").pack()
    username_entry = Entry(root,width=30)
    username_entry.pack()

    Label(root,text="Password").pack()
    password_entry = Entry(root,show="*",width=30)
    password_entry.pack()

    def login():

        if (
            username_entry.get() == ADMIN_USERNAME
            and
            password_entry.get() == ADMIN_PASSWORD
        ):

            messagebox.showinfo(
                "Success",
                "Admin Login Successful"
            )

            admin_dashboard()

        else:

            messagebox.showerror(
                "Error",
                "Invalid Admin Credentials"
            )

    Button(
        root,
        text="Login",
        width=20,
        bg="green",
        fg="white",
        command=login
    ).pack(pady=10)

    Button(
        root,
        text="Back",
        width=20,
        command=home_screen
    ).pack()
# ------------------------
# ACCOUNT DASHBOARD
# ------------------------

def account_dashboard():

    clear_screen()

    # ------------------------
    # FIXED BACK BUTTON AREA
    # ------------------------

    back_frame = Frame(
        root,
        bg="#EAF4FF"
    )

    back_frame.pack(
        side="bottom",
        fill="x"
    )

    Button(
        back_frame,
        text="Back",
        width=15,
        bg="#0A66C2",
        fg="white",
        font=("Segoe UI", 10, "bold"),
        command=customer_dashboard
    ).pack(pady=8)

    # ------------------------
    # SCROLLABLE AREA
    # ------------------------

    scroll_frame = Frame(
        root,
        bg="#EAF4FF"
    )

    scroll_frame.pack(
        side="top",
        fill="both",
        expand=True
    )

    # Canvas
    canvas = Canvas(
        scroll_frame,
        bg="#EAF4FF",
        highlightthickness=0
    )

    canvas.pack(
        side="left",
        fill="both",
        expand=True
    )

    # Scrollbar
    scrollbar = Scrollbar(
        scroll_frame,
        orient="vertical",
        command=canvas.yview
    )

    scrollbar.pack(
        side="right",
        fill="y"
    )

    canvas.configure(
        yscrollcommand=scrollbar.set
    )

    # ------------------------
    # FRAME INSIDE CANVAS
    # ------------------------

    content_frame = Frame(
        canvas,
        bg="#EAF4FF"
    )

    canvas_window = canvas.create_window(
        (0, 0),
        window=content_frame,
        anchor="nw"
    )

    # ------------------------
    # UPDATE SCROLL REGION
    # ------------------------

    def update_scroll(event=None):

        canvas.configure(
            scrollregion=canvas.bbox("all")
        )

    content_frame.bind(
        "<Configure>",
        update_scroll
    )

    # ------------------------
    # FRAME WIDTH = CANVAS WIDTH
    # ------------------------

    def resize_frame(event):

        canvas.itemconfig(
            canvas_window,
            width=event.width
        )

    canvas.bind(
        "<Configure>",
        resize_frame
    )

    # ------------------------
    # MOUSE WHEEL SCROLL
    # ------------------------

    def mouse_scroll(event):

        canvas.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
        )

    canvas.bind_all(
        "<MouseWheel>",
        mouse_scroll
    )

    # ------------------------
    # GET CUSTOMER DETAILS
    # ------------------------

    conn = sqlite3.connect("bank.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT account_no, name, balance
        FROM customers
        WHERE account_no=?
        """,
        (current_account,)
    )

    customer = cursor.fetchone()

    # ------------------------
    # GET LAST TRANSACTION
    # ------------------------

    cursor.execute(
        """
        SELECT type, amount, date_time
        FROM transactions
        WHERE account_no=?
        ORDER BY id DESC
        LIMIT 1
        """,
        (current_account,)
    )

    last_transaction = cursor.fetchone()

    conn.close()

    # ------------------------
    # ACCOUNT NOT FOUND
    # ------------------------

    if customer is None:

        messagebox.showerror(
            "Error",
            "Customer account not found."
        )

        home_screen()
        return

    account_no = customer[0]
    customer_name = customer[1]
    balance = float(customer[2])

    # ------------------------
    # HEADING
    # ------------------------

    Label(
        content_frame,
        text="ACCOUNT DASHBOARD",
        font=("Segoe UI", 22, "bold"),
        bg="#EAF4FF",
        fg="#003366"
    ).pack(pady=20)

    Label(
        content_frame,
        text=f"Welcome, {customer_name}",
        font=("Segoe UI", 14, "bold"),
        bg="#EAF4FF",
        fg="#003366"
    ).pack(pady=5)

    # ------------------------
    # ACCOUNT INFORMATION
    # ------------------------

    account_frame = Frame(
        content_frame,
        bg="white",
        bd=1,
        relief="solid"
    )

    account_frame.pack(
        pady=15,
        padx=30,
        fill="x"
    )

    Label(
        account_frame,
        text="ACCOUNT INFORMATION",
        font=("Segoe UI", 14, "bold"),
        bg="white",
        fg="#003366"
    ).pack(pady=12)

    Label(
        account_frame,
        text=f"Account Number : {account_no}",
        font=("Segoe UI", 11),
        bg="white"
    ).pack(pady=4)

    Label(
        account_frame,
        text=f"Customer Name : {customer_name}",
        font=("Segoe UI", 11),
        bg="white"
    ).pack(pady=4)

    # ------------------------
    # BALANCE
    # ------------------------

    balance_frame = Frame(
        content_frame,
        bg="#DFF3FF",
        bd=1,
        relief="solid"
    )

    balance_frame.pack(
        pady=10,
        padx=30,
        fill="x"
    )

    Label(
        balance_frame,
        text="AVAILABLE BALANCE",
        font=("Segoe UI", 12, "bold"),
        bg="#DFF3FF",
        fg="#003366"
    ).pack(
        pady=(12, 3)
    )

    Label(
        balance_frame,
        text=f"₹{balance:,.2f}",
        font=("Segoe UI", 24, "bold"),
        bg="#DFF3FF",
        fg="#003366"
    ).pack(
        pady=(3, 12)
    )

    # ------------------------
    # LAST TRANSACTION
    # ------------------------

    transaction_frame = Frame(
        content_frame,
        bg="white",
        bd=1,
        relief="solid"
    )

    transaction_frame.pack(
        pady=10,
        padx=30,
        fill="x"
    )

    Label(
        transaction_frame,
        text="LAST TRANSACTION",
        font=("Segoe UI", 14, "bold"),
        bg="white",
        fg="#003366"
    ).pack(pady=10)

    if last_transaction:

        transaction_type = last_transaction[0]
        transaction_amount = float(last_transaction[1])
        transaction_date = last_transaction[2]

        Label(
            transaction_frame,
            text=f"Type : {transaction_type}",
            font=("Segoe UI", 11),
            bg="white"
        ).pack(pady=3)

        Label(
            transaction_frame,
            text=f"Amount : ₹{transaction_amount:,.2f}",
            font=("Segoe UI", 11),
            bg="white"
        ).pack(pady=3)

        Label(
            transaction_frame,
            text=f"Date & Time : {transaction_date}",
            font=("Segoe UI", 10),
            bg="white"
        ).pack(pady=3)

    else:

        Label(
            transaction_frame,
            text="No transactions yet",
            font=("Segoe UI", 11),
            bg="white"
        ).pack(pady=10)

    # ------------------------
    # BUTTONS
    # ------------------------

    button_frame = Frame(
        content_frame,
        bg="#EAF4FF"
    )

    button_frame.pack(
        pady=15
    )

    # Deposit
    Button(
        button_frame,
        text="Deposit",
        width=15,
        bg="#0A66C2",
        fg="white",
        command=deposit_screen
    ).grid(
        row=0,
        column=0,
        padx=5,
        pady=5
    )

    # Withdraw
    Button(
        button_frame,
        text="Withdraw",
        width=15,
        bg="#0A66C2",
        fg="white",
        command=withdraw_screen
    ).grid(
        row=0,
        column=1,
        padx=5,
        pady=5
    )

    # Transfer
    Button(
        button_frame,
        text="Transfer",
        width=15,
        bg="#0A66C2",
        fg="white",
        command=transfer_screen
    ).grid(
        row=1,
        column=0,
        padx=5,
        pady=5
    )

    # Transaction History
    Button(
        button_frame,
        text="Transaction History",
        width=15,
        bg="#0A66C2",
        fg="white",
        command=history_screen
    ).grid(
        row=1,
        column=1,
        padx=5,
        pady=5
    )

    # ------------------------
    # EXTRA SPACE AT BOTTOM
    # ------------------------

    Label(
        content_frame,
        text="",
        bg="#EAF4FF"
    ).pack(pady=10)

    # ------------------------
    # START SCROLL AT TOP
    # ------------------------

    canvas.update_idletasks()

    canvas.yview_moveto(0)
    
def home_screen():

    clear_screen()

    Label(
        root,
        text="BANK MANAGEMENT SYSTEM",
        font=("Segoe UI", 22, "bold"),
        bg="#EAF4FF",
        fg="#003366"
    ).pack(pady=40)

    Button(
        root,
        text="Create Account",
        width=25,
        bg="#0A66C2",
        fg="white",
        command=create_account_screen
    ).pack(pady=10)

    Button(
        root,
        text="Customer Login",
        width=25,
        bg="green",
        fg="white",
        command=customer_login_screen
    ).pack(pady=10)

    Button(
        root,
        text="Admin Login",
        width=25,
        bg="orange",
        fg="white",
        command=admin_login_screen
    ).pack(pady=10)
    Button(
        root,
        text="Exit",
        width=25,
        bg="red",
        fg="white",
        command=root.destroy
    ).pack(pady=10)

home_screen()
root.mainloop()