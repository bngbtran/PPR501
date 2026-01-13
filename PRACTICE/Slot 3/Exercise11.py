# Exercise 11: Given a list fruits = ['mango', 'kiwi', 'strawberry', 'guava', 'pineapple', 'mandarin orange'].
# Make a list that contains each fruit with more than 5 characters
# Make a variable named fruits_with_letter_a that contains a list of only the fruits that contain the letter "a"
# Make a variable named fruits_with_two_a that contains a list of only the fruits that contain more than two letter "a"
# Những từ có chứa chữ a và lớn hơn 5 ký tự thì in hoa chữ cái đầu, không thỏa mãn điều kiện thì giữ nguyên 

fruits = ['mango', 'kiwi', 'strawberry', 'guava', 'pineapple', 'mandarin orange']
fruits_more_than_5_characters = []
fruits_with_letter_a = []
fruits_with_two_a = []
result = []

for f in fruits:
    if len(f) > 5:
        fruits_more_than_5_characters.append(f)

for f in fruits:
    if 'a' in f:
        fruits_with_letter_a.append(f)

for f in fruits:
    if f.count('a') > 2:
        fruits_with_two_a.append(f)

for f in fruits:
    if 'a' in f and len(f) > 5:
        result.append(f.capitalize())
    else:
        result.append(f)

print(fruits)
print("List of fruit contain more than 5 characters: ", fruits_more_than_5_characters)
print("List of fruit contain character 'a': ", fruits_with_letter_a)
print("List of fruit contain 2 characters 'a': ", fruits_with_two_a)
print("Normalize list of fruit contain character 'a' and more than 5 characters: ", result)