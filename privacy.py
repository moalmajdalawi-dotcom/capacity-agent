import re


def hide_personal_info(text, names=()):
    text = re.sub(r"\(?\d{3}\)?[-. ]?\d{3}[-. ]?\d{4}", "[PHONE]", text)
    text = re.sub(r"[A-Z]\d[A-Z] ?\d[A-Z]\d", "[POSTAL]", text)
    text = re.sub(r"\d{4}[-. ]\d{2}[-. ]\d{2}", "[DATE]", text)
    for name in names:
        text = re.sub(r"\b" + re.escape(name) + r"\b", "[NAME]", text, flags=re.IGNORECASE)
    return text


if __name__ == "__main__":
    note = "Mary Smith was born 1948-03-12. Call (905) 555-0142. Mary lives near L1G 4A5."
    print(hide_personal_info(note, ["Mary Smith", "Mary", "Smith"]))