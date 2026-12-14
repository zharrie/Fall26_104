import statistics
from collections import namedtuple 
#1.1
print("Name:\t Ada Lovelace\nRole:\tProgrammer\nEmail:\tnasirr2@montclair.edu - verified")
#1.2
f = float(input("farenheit value:...")) 
c=(f-32)*5/9 
print(f"{c}degC = {f}degF")
#1.3
print("Payroll report")             # bug 1 
wage = int("20")               # bug 2 
raise_pct = 1.05                      # bug 3  (meant: a 5% raise) 
new_wage = wage + wage * raise_pct  # bug 4
print(wage, new_wage)              # bug 4
#2.1
seconds = int(input("seconds?..."))
hours=seconds%3600
seconds-=hours*3600
minutes=(seconds)%60
seconds-=minutes*60
print(f"{hours}:{minutes}:{seconds}")
#2.2
integer22 = int(input("Enter a 4-digit integer: "))
thousands22 = (integer22 // 1000) % 10
hundreds22 = (integer22 // 100) % 10
tens22 = (integer22 // 10) % 10
ones = integer22 % 10
print(thousands22, hundreds22, tens22, ones)
#2.3
area = 12.5*8
cans = ceil(area/35)
budget = 100 - cans*24.99
print(f"Area: {area} | Cans: {cans}\nBudget:{budget}")
#3.1
scores = [88, 92, 79, 92, 65]
scores.append(95)
del scores[2]
print(len(scores),min(scores),max(scores),statistics.mean(scores))
#3.2
n = 1234567.891
k = 45
print(f"{n:,.2f} | {k:08b} | {k:x} | {k:05d} | {n:.3e}")
print(int(7.99), int("101101", 2), "18" + "18", int("18") + int("18"))
#3.3
Book = namedtuple("Book", ["title", "author", "year"])
catalog = {}
catalog["111"] = Book("Dune", "Herbert", 1965)
catalog["222"] = Book("Emma", "Austen", 1815)
catalog["111"] = catalog["111"]._replace(year=1966)
del catalog["222"]
print(catalog["111"].year, "222" in catalog, len(catalog))
#4.1
def is_leap(year):
    return (year%4 == 0 and year%100 != 0) or (year%400 == 0)
print(is_leap(2000),is_leap(2028))
#4.2
def shipping(weight, state):
    if weight <= 0:
        return None
    elif weight <= 2:
        cost = 5.00
    elif weight <= 10:
        cost = 9.50
    elif weight <= 20:
        cost = 15.00
    else:
        cost = 15.00 + (weight - 20) * 1.25
    if state in ("AK", "HI"):
        cost += 10.00
    return cost
tests = [(1.5, "NJ"), (10, "NY"), (24, "HI"), (0, "NJ")]
for weight, state in tests:
    result = shipping(weight, state)
    print(weight, state, "Invalid weight" if result is None else f"${result:.2f}")
#4.3
def classify(ch):
    if "0" <= ch <= "9":
        return "digit"
    elif "a" <= ch.lower() <= "z":
        if ch.lower() in "aeiou":
            return "vowel"
        return "consonant"
    else:
        return "other"

for ch in ("E", "7", "K", "?"):
    print(ch.lower() if ch == "K" else ch, classify(ch))
n = 17
print("even" if n % 2 == 0 else "odd")
print(not 4 == 5 or 3 > 2 and 1 > 5)