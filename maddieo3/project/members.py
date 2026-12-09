import csv

# library member & tracks borrowing activity
class Member:

    # initialize member w/ indentifying info and empty borrowing history
    def __init__(self, member_id: str, first_name: str, last_name: str):
        self.member_id = member_id
        self.first_name = first_name
        self.last_name = last_name
        # stores active & past loan record for member
        self.borrowing_history = []

    def add_loan_record(self, loan_dict: dict):
        self.borrowing_history.append(loan_dict)
        # add loan record to members borrowing history

    # return member info
    def summary(self):
        return f"{self.member_id} | {self.first_name} | {self.last_name}"

    # check whether member currently has any overdue items
    def is_overdue(self, current_date):
        for loan in self.borrowing_history:
            if loan["due_date"] < current_date and not loan.get("returned", False):
                return True
        return False


#add function to create borrowing history record




# create a loan record & add to member's borrowing history
def create_loan_record(member, item_id, title, checkout_date, due_date):
    """stores all checkout details needed for borrowing history"""
    loan = {
        "member_id": member.member_id,
        "item_id": item_id,
        "title": title,
        "checkout_date": checkout_date,
        "due_date": due_date
    }

    # saves loan to members record
    member.add_loan_record(loan)
    return loan

#pull member info, update file w/ item info, date checked out, due date, overdue, etc.

# append new loan record to loans csv file
def update_loan_file(loan):
    """ save loan info for long-term record keeping"""
    
    # open loans file in append mode to preserve existing records
    with open("loans.csv", "a", newline="") as file:
        
        # define columns used in loans csv file
        writer = csv.DictWriter(
            file,
            fieldnames = [
                "member_id",
                "item_id",
                "title",
                "checkout_date"<
                "due_date"
            ]
        )
        # write loan record as new row in csv file
        writer.writerow(loan)


