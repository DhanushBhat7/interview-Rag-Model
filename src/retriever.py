import pickle
import faiss
import numpy as np
from pathlib import Path
from embeddings import Embedding_model


class InterviewRetriever:

    def __init__(self):

        vector_folder = (Path(__file__).resolve().parent / "vector_store")

        self.index = faiss.read_index(
            str(vector_folder/"interview.index")
        )

        with open(
            vector_folder/"metadata.pkl",
            "rb"
        ) as file:

            self.documents = pickle.load(file)

        self.embedding_model = Embedding_model()


    def search(
        self,
        query,
        company=None,
        job_role=None,
        branch=None,
        top_k=8,
        year = None
    ):

        query_embedding = self.embedding_model.create_query_embedding(
            query
        )

        distances, indices = self.index.search(
            query_embedding.astype("float32"),
            self.index.ntotal
        )

        results = []

        for index in indices[0]:

            if index == -1:
                continue

            document = self.documents[index]

            metadata = document["metadata"]
            document_year =int(metadata.get("Year",0))

            if year is not None:
                if document_year != int(year):
                    continue

            score = 0

            # Company matching
            if company:

                document_company = str(
                    metadata.get("Company", "")
                ).lower()

                if company.lower() in document_company:

                    score += 3


            # Job Role matching
            if job_role:

                document_role = str(
                    metadata.get("Job Role", "")
                ).lower()

                if job_role.lower() in document_role:

                    score += 2


            # Branch matching
            if branch:

                document_branch = str(
                    metadata.get("Branch", "")
                ).lower()

                if branch.lower() in document_branch:

                    score += 1


            results.append(
                {
                    "document": document,
                    "score": score,
                    "year" : document_year
                }
            )


        # Sort using metadata relevance
        results.sort(
            key=lambda x: (x["score"],x["year"]),
            reverse=True
        )

        final_results = [
            item["document"]
            for item in results[:top_k]
        ]

        return final_results