# Bài tập 10:
# Tải file tại ĐÂY, và lấy các thông tin của một email như sau.
# - Email người gửi
# - Ngày giờ

f = open("D:/FSB - SEMESTER 1/PPR501/Slot 2/emails.txt", "r")

for line in f:
    if line.startswith("From "):
        parts = line.split()

        sender_email = parts[1]
        date_time = " ".join(parts[2:])

        print("Sender email:", sender_email)
        print("Date & time:", date_time)
        print("-" * 30)

f.close()