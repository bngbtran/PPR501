# # Exercise 6: Tạo class Vietnam với 2 def là capital và language (2 def đó sẽ in thủ đô của VN và ngôn ngữ của VN)
# Tạo class Japan tương tự như trên
# Tạo một def aboutCountry với input là object từ 2 class trên, trong def đó ta gọi 2 method (def) của input class

class Vietnam:
    def capital(self):
        print("Capital of Vietnam: Hanoi")

    def language(self):
        print("Language of Vietnam: Vietnamese")

class Japan:
    def capital(self):
        print("Capital of Japan: Tokyo")

    def language(self):
        print("Language of Japan: Japanese")

def aboutCountry(country):
    country.capital()
    country.language()

vn = Vietnam()
jp = Japan()

aboutCountry(vn)
print("-----")
aboutCountry(jp)
