# Exercise 3: my_list = ["gaeks", "geeg", "keek", "practice", "aa"]
# Tìm những string có tính đối xứng ở list trên

my_list = ["gaeks", "geeg", "keek", "practice", "aa"]
reverse_string = []

for s in my_list:
    if s == s[::-1]: 
        reverse_string.append(s)

print("Result: ", reverse_string)