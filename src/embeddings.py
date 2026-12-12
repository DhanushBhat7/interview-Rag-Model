from sentence_transformers import SentenceTransformer

class Embedding_model:
    def __init__(self):
        self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2",local_files_only=True)

    def create_embeddings(self,texts):
        embeddings = self.model.encode(texts,show_progress_bar=True)
        return embeddings

    def create_query_embedding(self,query):
        embedding =self.model.encode([query])
        return embedding
