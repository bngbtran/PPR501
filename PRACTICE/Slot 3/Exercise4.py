# Exercise 4: my_list = ["geeks", "geeg", "keegs", "practice", "aa"]
# Tìm những string có chứa những từ sau e,g,s,k

my_list = ["geeks", "geeg", "keegs", "practice", "aa"]
result = []

for s in my_list:
    if 'e' in s and 'g' in s and 's' in s and 'k' in s:
        result.append(s)

print("String contains 'e', 'g', 's', 'k' is: ", result)