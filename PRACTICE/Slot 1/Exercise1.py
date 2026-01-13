# Exercise #1: Write a program that iterates through the numbers from 1 to 50.
# • For multiples of three, print "Fizz".
# • For multiples of five, print "Buzz".
# • For numbers which are multiples of both three and five, print "FizzBuzz".
# • For all other numbers, print the number itself.

for number in range (1, 51):
    if number % 3 == 0 and number % 5 == 0:
        print("FizzBuzz")
    elif number % 3 == 0:
        print("Fizz")
    elif number % 5 == 0:
        print("Buzz")
    else:
        print(number)