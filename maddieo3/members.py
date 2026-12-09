import csv


# library member & tracks borrowing activity
class Member:
    # initialize member w/ identifying info and empty borrowing history
    def __init__(self, member_id: str, first_name: str, last_name: str):
        self.member_id = member_id
        self.first_name = first_name
        self.last_name = last_name
        # stores active & past loan record for member
        self.borrowing_history = []

    def add_loan_record(self, loan_dict: dict):
        # add loan record to members borrowing history
        self.borrowing_history.append(loan_dict)

    # return member info
    def summary(self):
        return f"{self.member_id} | {self.first_name} | {self.last_name}"

    # check whether member currently has any overdue items
    def is_overdue(self, current_date):
        for loan in self.borrowing_history:
            if loan["due_date"] < current_date and not loan.get("returned", False):
                return True
        return False


# add function to create borrowing history record


# create a loan record & add to member's borrowing history
def create_loan_record(member, item_id, title, checkout_date, due_date):
    """Stores all checkout details needed for borrowing history."""
    loan = {
        "member_id": member.member_id,
        "item_id": item_id,
        "title": title,
        "checkout_date": checkout_date,
        "due_date": due_date,
    }

    # saves loan to members record
    member.add_loan_record(loan)
    return loan


# pull member info, update file w/ item info, date checked out, due date, overdue, etc.


# append new loan record to loans csv file
def update_loan_file(loan):
    """Save loan info for long-term record keeping."""
    # open loans file in append mode to preserve existing records
    with open("loans.csv", "a", newline="", encoding="utf-8") as file:
        # define columns used in loans csv file
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "member_id",
                "item_id",
                "title",
                "checkout_date",
                "due_date",
            ],
        )
        # write loan record as new row in csv file
        writer.writerow(loan)

# load all members from members.csv into dictionary keyed by member_id
def load_members(filename="members.csv"):
    members = {}

    try:
        with open(filename, newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                member = Member(
                    row["member_id"],
                    row["first_name"],
                    row["last_name"],
                )
                members[member.member_id] = member

    except FileNotFoundError:
        print("members.csv not found.")

    return members

# load loan records from loan.csv and attach to matching member objs
def load_loans(members, filename="loans.csv"):
    try:
        with open(filename, newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                member_id = row["member_id"]

                if member_id in members:
                    members[member_id].add_loan_record(row)

    except FileNotFoundError:
        print("loans.csv not found.")