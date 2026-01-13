# Bài tập 7:
# 2.1 # Define a list 'a' with some duplicate and unique elements
# list_a = [10, 20, 30, 20, 10, 50, 60, 40, 80, 50, 40] -> [10, 20, 30, 40, 50, 60, 80]

list_a = [10, 20, 30, 20, 10, 50, 60, 40, 80, 50, 40]

unique_list = []

for item in list_a:
    if item not in unique_list:
        unique_list.append(item)

print("Unique list is: ", unique_list)