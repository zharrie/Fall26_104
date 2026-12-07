class Member:
    #member_id string
    #name string
    #borrowing_history list[dict]
    pass

def __init__(self, member_id: str, name: str):
    self.member_id = member_id
    self.name = name
    self.borrowing_history = []

def add_loan_record(self, loan_dict: dict):
    self.borrowing_history.append(loan_dict)

def summary(self):
    return f"{self.member_id} | {self.name}"

def to_txt_line(self):
    return f"{self.member_id}|{self.name}"

#add function to create borrowing history record
#pull member info, update file w/ item info, date checked out, due date, etc.