from search import search_guidelines

# Each question has the PDF pages that really answer it, checked by a person
QUESTIONS = [
    {"question": "Is someone pressuring her to give them money?", "pages": [19, 40]},
    {"question": "She never learned about money because her husband handled it all", "pages": [10]},
    {"question": "Can she say no to being assessed?", "pages": [13, 15]},
    {"question": "What does the law say about being incapable of managing property?", "pages": [18]},
    {"question": "Should I believe the family or the client?", "pages": [14]},
    {"question": "how to tell if someone's choice makes sense?", "pages": [20]},
    {"question": "how to run the interview? what point do i consider?", "pages": [18, 22]},
    {"question": "does she really need a guardian?", "pages": [25, 26]},
    # YOUR TURN: add 3 of your own here
]


if __name__ == "__main__":
    found = 0
    for item in QUESTIONS:
        pages = [result["page"] for result in search_guidelines(item["question"])]
        hit = any(page in pages for page in item["pages"])
        found = found + hit
        print("FOUND " if hit else "MISSED", item["question"])
        print("       wanted", item["pages"], "got", pages)

    print("Search score:", found, "out of", len(QUESTIONS))
