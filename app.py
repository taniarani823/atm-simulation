import json
from datetime import datetime
import os


class ATM:
    def __init__(self, data_file):
        self.data_file = data_file
        self.current_user = None
        self.load_data()

    def load_data(self):
        if not os.path.exists(self.data_file):
            self.accounts = {
                "1001": {
                    "name": "Demo User",
                    "pin": "1234",
                    "balance": 5000,
                    "transactions": [],
                    "failed_attempts": 0,
                    "locked": False
                }
            }
            self.save_data()
        else:
            with open(self.data_file, "r") as file:
                self.accounts = json.load(file)

    def save_data(self):
        with open(self.data_file, "w") as file:
            json.dump(self.accounts, file, indent=4)

    def login(self):
        acc_no = input("Enter Account Number: ").strip()

        if acc_no not in self.accounts:
            print("\n❌ Account not found.\n")
            return False

        if self.accounts[acc_no].get("locked", False):
            print("\n🔒 Account is locked due to multiple wrong PIN attempts.\n")
            return False

        pin = input("Enter PIN: ").strip()

        if self.accounts[acc_no]["pin"] == pin:
            self.current_user = acc_no
            self.accounts[acc_no]["failed_attempts"] = 0
            self.save_data()
            print(f"\n✅ Welcome, {self.accounts[acc_no]['name']}!\n")
            return True
        else:
            self.accounts[acc_no]["failed_attempts"] += 1

            if self.accounts[acc_no]["failed_attempts"] >= 3:
                self.accounts[acc_no]["locked"] = True
                print("\n🔒 Account locked after 3 wrong attempts.\n")
            else:
                left = 3 - self.accounts[acc_no]["failed_attempts"]
                print(f"\n❌ Wrong PIN. Attempts left: {left}\n")

            self.save_data()
            return False

    def show_menu(self):
        print("\n========== ATM MENU ==========")
        print("1. Check Balance")
        print("2. Deposit Money")
        print("3. Withdraw Money")
        print("4. Transaction History")
        print("5. Change PIN")
        print("6. Create New Account")
        print("7. Mini Statement (Last 5 Transactions)")
        print("8. Exit")

    def check_balance(self):
        balance = self.accounts[self.current_user]["balance"]
        print(f"💰 Current Balance: ₹{balance:.2f}")

    def add_transaction(self, type_, amount):
        transaction = {
            "type": type_,
            "amount": amount,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.accounts[self.current_user]["transactions"].append(transaction)

    def deposit(self):
        try:
            amount = float(input("Enter amount to deposit: ₹"))
            if amount <= 0:
                print("❌ Invalid amount.")
                return

            self.accounts[self.current_user]["balance"] += amount
            self.add_transaction("Deposit", amount)
            self.save_data()
            print("✅ Deposit successful.")
        except ValueError:
            print("❌ Enter a valid number.")

    def withdraw(self):
        try:
            amount = float(input("Enter amount to withdraw: ₹"))
            balance = self.accounts[self.current_user]["balance"]

            if amount <= 0:
                print("❌ Invalid amount.")
            elif amount > balance:
                print("❌ Insufficient balance.")
            else:
                self.accounts[self.current_user]["balance"] -= amount
                self.add_transaction("Withdraw", amount)
                self.save_data()
                print("✅ Withdrawal successful.")
        except ValueError:
            print("❌ Enter a valid number.")

    def show_transactions(self):
        transactions = self.accounts[self.current_user]["transactions"]

        if not transactions:
            print("📭 No transactions yet.")
            return

        print("\n--- Full Transaction History ---")
        for t in transactions:
            print(f"{t['time']} | {t['type']} | ₹{t['amount']}")

    def mini_statement(self):
        transactions = self.accounts[self.current_user]["transactions"][-5:]

        if not transactions:
            print("📭 No recent transactions.")
            return

        print("\n--- Last 5 Transactions ---")
        for t in transactions:
            print(f"{t['time']} | {t['type']} | ₹{t['amount']}")

    def change_pin(self):
        old_pin = input("Enter current PIN: ").strip()

        if old_pin != self.accounts[self.current_user]["pin"]:
            print("❌ Incorrect current PIN.")
            return

        new_pin = input("Enter new 4-digit PIN: ").strip()

        if len(new_pin) != 4 or not new_pin.isdigit():
            print("❌ PIN must be exactly 4 digits.")
            return

        self.accounts[self.current_user]["pin"] = new_pin
        self.save_data()
        print("✅ PIN changed successfully.")

    def create_account(self):
        acc_no = input("Enter new account number: ").strip()

        if acc_no in self.accounts:
            print("❌ Account already exists.")
            return

        name = input("Enter account holder name: ").strip()
        pin = input("Set 4-digit PIN: ").strip()

        if len(pin) != 4 or not pin.isdigit():
            print("❌ PIN must be exactly 4 digits.")
            return

        self.accounts[acc_no] = {
            "name": name,
            "pin": pin,
            "balance": 0,
            "transactions": [],
            "failed_attempts": 0,
            "locked": False
        }

        self.save_data()
        print("✅ New account created successfully.")

    def run(self):
        if not self.login():
            return

        while True:
            self.show_menu()
            choice = input("Enter choice: ").strip()

            if choice == "1":
                self.check_balance()
            elif choice == "2":
                self.deposit()
            elif choice == "3":
                self.withdraw()
            elif choice == "4":
                self.show_transactions()
            elif choice == "5":
                self.change_pin()
            elif choice == "6":
                self.create_account()
            elif choice == "7":
                self.mini_statement()
            elif choice == "8":
                print("🙏 Thank you for using ATM.")
                break
            else:
                print("❌ Invalid choice.")


if __name__ == "__main__":
    atm = ATM("accounts.json")
    atm.run()
