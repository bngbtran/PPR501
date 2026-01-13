# Bài tập 2:
# Đóng gói mã này trong một hàm có tên là string_counter và tổng quát hóa nó để nó chấp nhận chuỗi và ký tự làm đối số.

def string_counter(text, char):
    count = 0
    i = 0

    while i < len(text):
        if text[i] == char:
            count += 1
        i += 1

    return count