import re

mahfooz_speech = "have a good day mahfooz"

outcome = re.search(r"mahfooz",mahfooz_speech)

print("outcome".group())