import statistics
print("Name:\t Ada Lovelace\nRole:\tProgrammer\nEmail:\tnasirr2@montclair.edu - verified") #1.1
f = float(input("farenheit value:...")) #1.2
c=(f-32)*5/9 
print(f"{c}degC = {f}degF")
#fixed all bugs 1.3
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
