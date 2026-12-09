#14.4-A  reverse_string(s) without slicing [::-1].     "abc" -> "cba"
#  14.4-B  count_char(s, ch).                  count_char("banana", "a") -> 3


def count_char(word,letter,index=0):
    if index==len(word)-1:
        return int(word[index]==letter)
    else:
        if  word[index] == letter:
            return 1 + count_char(word,letter,index+1)
        else:
            return count_char(word,letter,index+1)

print(count_char("banana",'a'))