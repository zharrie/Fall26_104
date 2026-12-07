#base class + child classes

class LibraryItem:
    def __init__(self, item_id, title, author, genre, loan_period, available=True):
        self.item_id = item_id
        self.title = title
        self.author = author
        self.genre = genre
        self.loan_period = loan_period
        self.available = available

    def display_info(self):
        return (
            f"ID: {self.item_id}\n"
            f"Title: {self.title}\n"
            f"Author: {self.author}\n"
            f"Genre: {self.genre}\n"
            f"Available: {'Yes' if self.available else 'No'}\n"
        )

class Book(LibraryItem):
    def __init__(self, item_id, title, author, genre, page_count):
        super().__init__(item_id, title, author, genre, loan_period=14)
        self.page_count = page_count

    def display_info(self):
        return(
            super().display_info() + f"Page Count: {self.page_count}\n"
        )



class Magazine(LibraryItem):
    def __init__(self, item_id, title, author, genre, issue_number):
        super().__init__(item_id, title, author, genre, loan_period=7)
        self.issue_number = issue_number

    def display_info(self):
            return(
                super().display_info() + f"Issue Number: {self.issue_number}\n"
            )


class DVD(LibraryItem):
    def __init__(self, item_id, title, author, genre, runtime):
        super().__init__(item_id, title, author, genre, loan_period=4)
        self.runtime = runtime

    def display_info(self):
        return(
            super().display_info() + f"Runtime: {self.runtime} minutes\n"
        )