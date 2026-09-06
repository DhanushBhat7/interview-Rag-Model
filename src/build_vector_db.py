import os 
import pickle
import faiss
from dataloader import load_excel,convert_to_documents
from embeddings import Embedding_model

EXCEL_FILE = "D:\learning\interview Rag Model\data\knowledge_base.xls"
VECTOR_FOLDER = "vector_store"

def build_vector_database():
    excel_data = load_excel(EXCEL_FILE)
    documents = convert_to_documents(excel_data)

    texts = [document["text"] for document in documents]

    embedding_model = Embedding_model()
    embeddings = embedding_model.create_embeddings(texts)
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings.astype("float32"))

    os.makedirs(VECTOR_FOLDER,exist_ok=True)

    faiss.write_index(index , f"{VECTOR_FOLDER}/interview.index")
    with open(f"{VECTOR_FOLDER}/metadata.pkl","wb") as file:
        pickle.dump(documents,file)
    print("Vector Database created sucessfully")

if __name__ == "__main__":
    build_vector_database()

