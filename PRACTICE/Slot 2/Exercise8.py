# Bài tập 8: Tải xuống bản sao của file từ: www.py4e.com/code3/romeo.txt
# Viết chương trình để mở tệp romeo.txt và đọc từng dòng một. Đối với mỗi dòng, chia dòng thành danh sách các từ bằng cách sử dụng phương thức split.
# Đối với mỗi từ, hãy kiểm tra xem từ đó đã có trong danh sách chưa. Nếu từ không có trong danh sách, hãy thêm từ đó vào danh sách. (lưu ý chỉ lấy những từ có trên 2 ký tự)
# Khi chương trình hoàn thành, sắp xếp và in các từ kết quả theo thứ tự bảng chữ cái.

f = open("D:/FSB - SEMESTER 1/PPR501/Slot 2/romeo.txt", "r")

words = []

for line in f:
    line_words = line.split()
    for word in line_words:
        if len(word) > 2:
            if word not in words:
                words.append(word)

f.close()

words.sort()
print(words)