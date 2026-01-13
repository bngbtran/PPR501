# Bài tập 4:
# >>> data = 'From stephen.marquard@uct.ac.za Sat Jan 5 09:14:16 2008'
# Bóc tách email của string trên với các method.

data = 'From stephen.marquard@uct.ac.za Sat Jan 5 09:14:16 2008'

email = data.split()[1]
print("Email is: ", email)