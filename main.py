from enum import Enum
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from database import get_expenses, get_total_cents, init_db, insert_expense

class CommandResult(Enum):
    SUCCESS = 1
    ERROR = 2
    EXIT = 3

CATEGORIES = (
    "Food",
    "Transportation",
    "Utilities",
    "Entertainment",
    "Shopping",
    "Health",
    "Other",
)


class App:
    def __init__(self):

        self.commands = {
            "1": self.add_expense,
            "2": self.view_expenses,
            "3": self.view_total_spending,
            "4": self.exit
        }

    def run(self):
        while True:

            choice = input("""
===== Personal Expense Tracker =====

1. Add expense
2. View expenses
3. View total spending
4. Exit

Enter your choice (type the number): """)


            result = self.run_command(choice)

            if result == CommandResult.EXIT:
                break


            if result == CommandResult.ERROR:
                print("Input not in choices.")



    def run_command(self, choice):
        if choice not in self.commands:
            return CommandResult.ERROR

        else:
            return self.commands[choice]()

    def add_expense(self):
        questions = [
            (
                "Categories",
                "Choose one of the categories below.\n\n" + "\n".join(CATEGORIES),
                "Choose a Category: ",
            ),
            (
                "Description",
                "Enter a short note, such as Shopee purchase. Press Enter to skip.",
                "Add a Description: ",
            ),
            (
                "Amount",
                "Enter an amount in pesos greater than zero, such as 905.70.",
                "Enter the Amount: ",
            ),
            (
                "Date",
                "Use YYYY-MM-DD, today, yesterday, or a phrase like 3 days ago.",
                "Enter the Date: ",
            ),
        ]

        answers = []
        for title, instructions, prompt in questions:
            heading = f"\n================ {title} ================"
            print(f"\n{heading}\n")
            print(instructions)
            print(f"\n{'=' * (len(heading)-1)}\n")
            while True:
                answer = input(prompt).strip()

                if title == "Categories" and answer not in CATEGORIES:
                    print("Choose a category from the list above.")
                    continue

                elif title == "Amount":
                    try:
                        amount = Decimal(answer)
                    except InvalidOperation:
                        print("Enter a number, such as 905.70.")
                        continue

                    if not amount.is_finite() or amount <= 0:
                        print("Enter a finite amount greater than zero.")
                        continue

                    try:
                        rounded_amount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                    except InvalidOperation:
                        print("Enter a smaller amount.")
                        continue

                    if rounded_amount == 0:
                        print("The amount rounds to zero. Enter a larger amount.")
                        continue

                    if rounded_amount > Decimal("92233720368547758.07"):
                        print("Amount is too large to save. Enter a smaller amount.")
                        continue
                    
                    answer = rounded_amount

                elif title == "Date":
                    today = date.today()
                    date_text = answer.lower()

                    try:
                        if date_text == "today":
                            parsed_date = today
                        elif date_text == "yesterday":
                            parsed_date = today - timedelta(days=1)
                        elif date_text.endswith(" days ago"):
                            days = int(date_text.removesuffix(" days ago"))
                            if days < 0:
                                raise ValueError
                            parsed_date = today - timedelta(days=days)
                        else:
                            parsed_date = date.fromisoformat(date_text)
                            if parsed_date.isoformat() != date_text:
                                raise ValueError
                    except (ValueError, OverflowError):
                        print("Enter YYYY-MM-DD, today, yesterday, or N days ago. YYYY-MM-DD must be a real date.")
                        continue

                    if parsed_date > today:
                        print("The expense date must be today or earlier.")
                        continue

                    answer = parsed_date

                break

            answers.append(answer)

        category, description, amount, expense_date = answers

        insert_expense(
            expense_date=expense_date.isoformat(),
            category=category,
            amount_cents=int(amount * 100),
            description=description,
        )


        print("Expense added.")

        return CommandResult.SUCCESS

    def view_expenses(self):
        expenses = get_expenses()
        if not expenses:
            print("No expenses recorded yet.")
            return CommandResult.SUCCESS

        for expense_date, category, amount_cents, description in expenses:
            amount = Decimal(amount_cents) / 100
            print(
                f"| {expense_date} "
                f"| {category:^14} "
                f"| {amount:>10.2f} "
                f"| {description}"
            )

        return CommandResult.SUCCESS

    def view_total_spending(self):
        total_amount = Decimal(get_total_cents()) / 100

        print(f"Total spending: ₱{total_amount:.2f}")

        return CommandResult.SUCCESS



    def exit(self):
        return CommandResult.EXIT



if __name__ == "__main__":
    init_db()
    app = App()
    app.run()