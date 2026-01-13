# Bài tập 14:
# Tạo 1 ma trận với kích thước 3*4 với số từ 0 đến 11.
# Tạo 1 ma trận khác với kích thước 3*4 với số từ 12 đến 23.
# Ghép 2 ma trận đó lại với nhau.
# Sort ma trận theo giá trị từ cao đến thấp.
# In ra index của giá trị max
# In ra index của giá trị > 10

import numpy as np

a = np.arange(0, 12).reshape(3, 4)
b = np.arange(12, 24).reshape(3, 4)

print("Matrix a:")
print(a)

print("\nMatrix b:")
print(b)

c = np.concatenate((a, b), axis=0)
print("\nConcatenated matrix:")
print(c)

sorted_c = np.sort(c, axis=None)[::-1]
print("\nSorted values (high → low):")
print(sorted_c)

max_index = np.unravel_index(np.argmax(c), c.shape)
print("\nIndex of max value:", max_index)

indexes_gt_10 = np.where(c > 10)
print("\nIndexes of values > 10:")
print(indexes_gt_10)