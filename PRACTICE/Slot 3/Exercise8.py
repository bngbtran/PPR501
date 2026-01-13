# Exercise 8: Hãy xem xét đoạn code này, sao chép một array (mảng) và biến mỗi chữ cái trong array này thành chữ viết hoa. 
# Nó thực hiện điều này bằng cách lặp lại từng mục trong array.
# letters = ['a', 'b', 'c', 'd']

letters = ['a', 'b', 'c', 'd']
print(letters)

upper_letters = [x.upper() for x in letters]

print("Result: %s" %upper_letters)
