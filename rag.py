from pypdf import PdfReader

CHUNK_WORDS = 150
OVERLAP = 30


# Cuts one long list of words into overlapping pieces
def split_words(words):
    pieces = []
    start = 0
    while start < len(words):
        end = start + CHUNK_WORDS
        pieces.append(" ".join(words[start:end]))
        if end >= len(words):
            break
        start = end - OVERLAP
    return pieces


# Reads the PDF and returns every piece with the page it came from
def make_chunks(pdf_file):
    chunks = []
    for page_number, page in enumerate(PdfReader(pdf_file).pages, start=1):
        for piece in split_words(page.extract_text().split()):
            chunks.append({"page": page_number, "text": piece})
    return chunks


if __name__ == "__main__":
    chunks = make_chunks("guidelines.pdf")
    print("Number of chunks:", len(chunks))
    print(chunks[20])