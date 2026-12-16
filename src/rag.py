from retriever import InterviewRetriever
import ollama

import threading
from cache import Answercache

generation_lock = threading.Lock()

class InterviewRAG:

    def __init__(self):
        self.retriver = InterviewRetriever()
        self.model = "qwen3:1.7b"
        self.cache = Answercache()

    def generate_uncached_answer(self, company, job_role, user_ques, year=None):

        query = f"""
        company: {company}
        jobrole: {job_role}
        userquestion: {user_ques}
        """

        # Retrieve relevant documents
        results = self.retriver.search(
            query=query,
            company=company,
            job_role=job_role,
            top_k=8,
            year=year
        )

        # Check if information is available
        if not results:
            return (
                "No matching information is available in the knowledge base.",
                []
            )

        # Combine retrieved documents
        context = "\n\n".join(
            result["text"] for result in results
        )

        # System instructions
        system_prompt = """
        You are an AI Interview Preparation Assistant.

        Your purpose is to help students prepare for job interviews.

        IMPORTANT RULES:

        1. Use the retrieved knowledge base as your primary source.
        2. Do not invent company-specific interview processes.
        3. If information is not available, clearly say:
           "This information is not available in the knowledge base."
        4. Always provide structured answers.
        5. Focus on helping students prepare effectively.
        6. Always mention the year of company-specific information.
        7. Prefer the latest relevant information if no year is selected.
        8. If a specific year is selected, use that year's information.
        9. Do not mix conflicting interview processes from different years.
        10. Do not present historical information as current information.
        """

        # Determine requested year
        requested_year = year if year is not None else "Latest Available"

        # User prompt
        user_prompt = f"""
        STUDENT INFORMATION:
        Company: {company}
        Job Role: {job_role}
        Interview Year: {requested_year}

        RETRIEVED KNOWLEDGE BASE:
        {context}

        USER QUESTION:
        {user_ques}

        Provide a helpful and structured answer.
        """

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        # Generate answer using local Qwen model
        completion = ollama.chat(
            model=self.model,
            messages=messages,
            think=False,
            options={
                "temperature": 0.4,
                "num_predict": 1200
            }
        )

        # Extract generated answer
        answer = completion["message"]["content"]

        return answer, results

    
    def generate_answer(
        self, company, job_role, user_ques, year=None
    ):

        # Step 1: Generate unique cache key
        key = self.cache.generate_key(
            company,
            job_role,
            user_ques,
            year
        )

        # Step 2: Check existing cache
        cached = self.cache.get(key)

        if cached is not None:

            print("CACHE HIT")

            return cached

        # Step 3: Limit simultaneous model requests
        acquired = generation_lock.acquire(timeout=60)

        if not acquired:

            return (
                "The server is busy. Please try again shortly.",
                []
            )

        try:

            # Step 4: Check cache again
            cached = self.cache.get(key)

            if cached is not None:

                print("CACHE HIT AFTER WAITING")

                return cached

            print("CACHE MISS - Calling Ollama")

            # Step 5: Run existing RAG pipeline
            answer, results = self.generate_uncached_answer(
                company,
                job_role,
                user_ques,
                year
            )

            # Step 6: Save successful answers
            if answer.strip() and results:

                self.cache.save(
                    key,
                    answer,
                    results
                )

            return answer, results

        finally:

            generation_lock.release()
