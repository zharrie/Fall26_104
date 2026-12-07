# Create class Vehicle with __init__(self, make, year) and
#       describe() that prints "2020 Ford". Create Truck(Vehicle) that
#       adds payload and EXTENDS describe() to also print the payload.


class Vehicle:
    def __init__(self, make, year):
        self.make = make
        self.year = year
    def describe(self):
        print(f"{self.year} {self.make}")

class Truck(Vehicle):
    def __init__(self, make, year, payload):
        super().__init__(make, year)
        self.payload = payload

    def describe(self):
        super().describe()
        print(f"Payload: {self.payload} lbs")

mytruck = Truck("Ford", "2020", "3,270")
mytruck.describe()
