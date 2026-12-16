# count_char(s, ch).                  count_char("banana", "a") -> 3


def count_char(s, ch):
    if s == "":
        return 0
    elif s[0] == ch:
        return 1 + count_char(s[1:], ch)
    else:
        return count_char(s[1:], ch)

print(count_char("Mississippi", "s"))