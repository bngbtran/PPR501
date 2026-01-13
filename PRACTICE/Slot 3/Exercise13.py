# Exercise 13: cho 2 list sau colors = [‘C’, ‘R’, ‘CH’, ‘B’] và atts = [‘1’, ‘2’,’3’,’4’]. Hãy tạo một list với 4 lá bài [‘1C’, ‘2R’, ‘3CH, ‘4B’’]

colors = ['C', 'R', 'CH', 'B']
atts = ['1', '2', '3', '4']

cards = [a + c for a, c in zip(atts, colors)]

print(cards)
