from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class CodeIndexer:
    """Build a lightweight TF-IDF index for source code chunks."""

    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            preprocessor=lambda text: text.replace("_", " "),
            token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z0-9]*\b",
            ngram_range=(1, 2),
        )
        self.chunks = []
        self.vectors = None

    def build_index(self, chunks: list[dict]) -> None:
        """Convert code chunks into searchable TF-IDF vectors."""

        if not chunks:
            raise ValueError("Cannot build an index from empty chunks.")

        self.chunks = chunks

        documents = [
            chunk["content"]
            for chunk in chunks
        ]

        self.vectors = self.vectorizer.fit_transform(documents)

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """Find the most relevant code chunks for a query."""

        if self.vectors is None:
            raise ValueError("Build the index before searching.")

        if not query.strip():
            raise ValueError("Search query cannot be empty.")

        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        query_vector = self.vectorizer.transform([query])

        scores = cosine_similarity(
            query_vector,
            self.vectors,
        ).flatten()

        ranked_indices = scores.argsort()[::-1][:top_k]

        results = []

        for index in ranked_indices:
            results.append({
                "chunk": self.chunks[index],
                "score": float(scores[index]),
            })

        return results