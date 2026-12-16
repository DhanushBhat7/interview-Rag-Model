import os 
import pickle
import faiss
from dataloader import load_all_documents
from embeddings import Embedding_model
from pathlib import Path
from cache import Answercache

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FOLDER = BASE_DIR / "data"
VECTOR_FOLDER = BASE_DIR / "src" / "vector_store"

def build_vector_database():
    print("Loading Knowledge Database")
    documents = load_all_documents(DATA_FOLDER)
    if not documents:
        print("No documents found.")
        return
    print(f"Total documents: {len(documents)}")
    texts = [document["text"] for document in documents]

    embedding_model = Embedding_model()
    embeddings = embedding_model.create_embeddings(texts)
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings.astype("float32"))

    VECTOR_FOLDER.mkdir(
        parents=True,
        exist_ok=True
    )


    faiss.write_index(
        index,
        str(VECTOR_FOLDER / "interview.index")
    )

    with open(
        VECTOR_FOLDER / "metadata.pkl",
        "wb"
    ) as file:

        pickle.dump(documents, file)

    print("Vector Database updated successfully!")

    print(f"Total vectors: {index.ntotal}")

    cache = Answercache()
    cache.clear()
    print("Knowledge base updated successfully.")
    print("Old cached answers removed.")


if __name__ == "__main__":

    build_vector_database()

