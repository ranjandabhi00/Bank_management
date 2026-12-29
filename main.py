from database import create_database
from customer import create_account, login
from admin import admin_login


print("Program started")


def main():

    create_database()

    while True:

        print("\n================================")
        print("    BANK MANAGEMENT SYSTEM")
        print("================================")

        print("1. Create Customer Account")
        print("2. Customer Login")
        print("3. Admin Login")
        print("4. Exit")

        choice = input("Enter Your Choice: ")

        if choice == "1":

            create_account()

        elif choice == "2":

            login()

        elif choice == "3":

            admin_login()

        elif choice == "4":

            print("\nThank You For Using Bank Management System")

            break

        else:

            print("Invalid Choice")


if __name__ == "__main__":

    main()