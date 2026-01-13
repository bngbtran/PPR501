# Exercise #3: Simulate a login system. Define a correct username ('admin') and password ('password123').
# • The program should repeatedly ask the user for a username and password.
# • Use a while loop that continues until the user enters the correct combination.
# • If the login is successful, print: "Login Successful! Welcome, admin."
# • If the user makes 3 failed attempts, print: "Account locked. Too many failed attempts." and exit the loop.

username = "admin"
password = "password123"
count = 0

while count < 3:
    print("Input username:")
    input_username = input()

    print("Input password:")
    input_password = input()

    if input_username == username and input_password == password:
        print("Login Successfully !!! Welcome, admin.")
        break
    else:
        count += 1
        print("Login Failed !!!")

if count == 3:
    print("Account locked. Too many failed attempts !!!")
