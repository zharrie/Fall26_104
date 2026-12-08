#base class + child classes


class LibraryItem:
    # initialize common item attributes
    def __init__(self, item_id, title, author, genre, loan_period, available=True):
        self.item_id = item_id
        self.title = title
        self.author = author
        self.genre = genre
        self.loan_period = loan_period
        self.available = available

    # display item info
    def display_info(self):
        return (
            f"ID: {self.item_id}\n"
            f"Title: {self.title}\n"
            f"Author: {self.author}\n"
            f"Genre: {self.genre}\n"
            f"Available: {'Yes' if self.available else 'No'}\n"
        )

class Book(LibraryItem):
    # book has 14 day loan period
    def __init__(self, item_id, title, author, genre, page_count):
        super().__init__(item_id, title, author, genre, loan_period=14)
        self.page_count = page_count
    # display specific info for book
    def display_info(self):
        return(
            super().display_info() + f"Page Count: {self.page_count}\n"
        )



class Magazine(LibraryItem):
    # magazines have 7 day loan period
    def __init__(self, item_id, title, author, genre, issue_number):
        super().__init__(item_id, title, author, genre, loan_period=7)
        self.issue_number = issue_number

    # show specific info for magazine
    def display_info(self):
            return(
                super().display_info() + f"Issue Number: {self.issue_number}\n"
            )


class DVD(LibraryItem):
    # DVD has 4 day loan period
    def __init__(self, item_id, title, author, genre, runtime):
        super().__init__(item_id, title, author, genre, loan_period=4)
        self.runtime = runtime

    # show specific info for DVDs
    def display_info(self):
        return(
            super().display_info() + f"Runtime: {self.runtime} minutes\n"
        )