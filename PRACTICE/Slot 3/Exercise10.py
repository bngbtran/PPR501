# Exercise 10: Using list comprehension, construct a list from the squares of each element in the list, if the square is greater than 50.
# list_in = [1, 4, 5,38,93,54,23]

list_in = [1, 4, 5, 38, 93, 54, 23]

result = [x**2 for x in list_in if x**2 > 50]

print(result)
