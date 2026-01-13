# Exercise 2: list_goc = [10, 9, 8, 7, 6, 1, 2, 3, 4, 5]
# Chỉ lấy như số nhỏ hơn 7

list_goc = [10, 9, 8, 7, 6, 1, 2, 3, 4, 5]
list_moi = list(filter(lambda a: (a > 7) , list_goc))
print(list_moi)