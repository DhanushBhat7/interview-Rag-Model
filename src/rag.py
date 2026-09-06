import os
from dotenv import load_dotenv
from huggingface_hub import InferenceClient
from retriever import InterviewRetriever

load_dotenv()

class InterviewRAG:
    def __init__(self):
        self.retriver = InterviewRetriever()
        self.client = InferenceClient(api_key=os.getenv("HF_TOKEN"),provider="auto")
        self.model = "openai/gpt-oss-120b"

    def generate_answer(self,company,job_role,user_ques):
        query = f"""company : {company} jobrole : {job_role} userquestion: {user_ques}"""
        results = self.retriver.search(query=query,company=company,job_role=job_role,top_k=8)

        context = "\n\n".join(result["text"] for result in results)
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
            """

        user_prompt = f"""
            STUDENT INFORMATION:
            Company: {company}
            Job Role: {job_role}

            RETRIEVED KNOWLEDGE BASE:
            {context}

            USER QUESTION:

            {user_ques}

            Provide a helpful and structured answer.
            """
        messages = [{"role": 'system', "content" : system_prompt},{"role": 'user', "content" : user_prompt}]
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=1200,
            temperature=0.4
        )
        answer = completion.choices[0].message.content
        return answer,results

