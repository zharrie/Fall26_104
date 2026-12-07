#Write a while loop that prints total while it is <= 25, 
# doubling it each time. What are the three numbers printed?

#total = 5
#while total <= 25:
#    print(total)
#    total *= 2
#

#task("temperatures = [30, 20, 2, -5, -15, -8, -1, 0, 5, 35]."
#         "\n     Use a for loop to count how many are below freezing (< 0).")

#temperatures = [30, 20, 2, -5, -15, -8, -1, 0, 5, 35]
#count = 0

#for temp in temperatures:
#    if temp < 0:
#        count += 1
#print(count)

num_list = [8,2,1,3,4,7,6]

for index, value in enumerate(num_list):
    if index == value:
        print("*", end="")
    print(value, end=" ")