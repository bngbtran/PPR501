# Bài tập 12:
# Tạo một ma trận với giá trị tăng dần từ trái qua phải và từ trên xuống dưới với shape là (2, 2)
# Tạo một ma trận khác với giá trị giảm dần từ trái qua phải và từ trên xuống dưới với shape là (2, 2)
# Sau đó, thực hiện 2 phép tính này để nhận xét kết quả:
# ● np.multiply(x,y)
# ● np.dot(x,y)

import numpy as np

x = np.array([[1, 2],
              [3, 4]])

y = np.array([[4, 3],
              [2, 1]])

multiply_result = np.multiply(x, y)
print("np.multiply(x, y):")
print(multiply_result)