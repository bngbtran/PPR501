# Exercise #2: Ask the user to enter a positive integer. Write a program that calculates the factorial of that number.
# • The factorial of a non-negative integer n, denoted by n!, is the product of all positive integers less than or equal to n.
# • For example, 5! = 5 * 4 * 3 * 2 * 1 = 120$

print("Input a positive number:5")
number = int(input())

if number < 0:
    print("Please enter a positive integer !!!")
else:
    factorial = 1
    for i in range(1, number + 1):
        factorial *= i

    print(f"{number}! = {factorial}")