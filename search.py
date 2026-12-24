from functools import lru_cache

import numpy as np
from fastembed import TextEmbedding

from rag import make_chunks

# Results below this score are probably not about the question
MIN_SCORE = 0.55


# Turns every chunk into a list of numbers that captures its meaning.
# lru_cache remembers the result, so this slow step only happens once per run
@lru_cache
def load_index():
    chunks = make_chunks("guidelines.pdf")
    model = TextEmbedding("BAAI/bge-small-en-v1.5")
    vectors = np.array(list(model.embed([chunk["text"] for chunk in chunks])))
    return chunks, model, vectors


# Drops weak results, like the ones we got for "best pizza in Oshawa"
def keep_good(results):
    return [result for result in results if result["score"] >= MIN_SCORE]


# Finds the chunks whose meaning is closest to the question
def search_guidelines(question, top=3):
    chunks, model, vectors = load_index()
    question_vector = list(model.query_embed(question))[0]
    scores = vectors @ question_vector
    best = np.argsort(scores)[::-1][:top]
    return keep_good([{"score": float(scores[i]), **chunks[i]} for i in best])


if __name__ == "__main__":
    results = search_guidelines(input("Ask the guidelines: "))
    if not results:
        print("Nothing relevant found.")
    for result in results:
        print()
        print("Page", result["page"], "| score", round(result["score"], 2))
        print(result["text"][:300])
