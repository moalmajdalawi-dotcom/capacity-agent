def find_sentences(note, word):
    sentences = note.split(". ")

    for sentence in sentences:
        if word.lower() in sentence.lower():
                print("-", sentence)


note = "Client knows her monthly income. Client is unsure about her debts."

find_sentences(note, "Income")

