import streamlit as st
from rag import InterviewRAG
from pdf_generator import generate_pdf


st.set_page_config(
    page_title="InterviewIntel AI",
    page_icon="🎓",
    layout="wide"
)


# -------------------------
# SESSION STATE
# -------------------------

if "messages" not in st.session_state:

    st.session_state.messages = []

@st.cache_resource
def load_rag():

    return InterviewRAG()

if "rag" not in st.session_state:

    with st.spinner("Loading AI system..."):

        st.session_state.rag = InterviewRAG()


# -------------------------
# HEADER
# -------------------------

st.title("🎓 InterviewIntel AI")

st.write(
    "Your AI-powered interview preparation assistant"
)

st.divider()


# -------------------------
# SIDEBAR INPUTS
# -------------------------

with st.sidebar:

    st.header("🎯 Your Interview Details")



    company = st.text_input(
        "Target Company",
        placeholder="Example: Amazon"
    )


    job_role = st.text_input(
        "Target Job Role",
        placeholder="Example: Software Engineer"
    )


    st.divider()

    if st.button("Clear Chat"):

        st.session_state.messages = []
        st.session_state.pdf_data = None
        st.session_state.pdf_name = "interview_report.pdf"

        st.rerun()


# -------------------------
# DISPLAY CHAT
# -------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(
            message["content"]
        )


# -------------------------
# DEFAULT QUESTION
# -------------------------

if len(st.session_state.messages) == 0:

    st.info(
        """
Enter your Company and Job Role.

Then ask questions like:

- What is the hiring process?
- What technical questions should I prepare?
- Give me a preparation roadmap.
- What skills are required?
- Generate a complete interview preparation plan.
        """
    )


# -------------------------
# CHAT INPUT
# -------------------------

if "pdf_data" not in st.session_state:
        st.session_state.pdf_data = None

if "pdf_name" not in st.session_state:
    st.session_state.pdf_name = "interview_report.pdf"

question = st.chat_input(
    "Ask about your interview preparation..."
)


if question:

    if not company:

        st.warning(
            "Please enter a target company first."
        )

        st.stop()


    if not job_role:

        st.warning(
            "Please enter a job role first."
        )

        st.stop()


    # Save user message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": question
        }
    )


    with st.chat_message("user"):

        st.markdown(question)


    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner(
            "Searching knowledge base and generating answer..."
        ):
            answer, sources = (
                st.session_state.rag.generate_answer(

                    company=company,

                    job_role=job_role,

                    user_ques=question,

                )
            )
            st.session_state.pdf_data = generate_pdf(
                company=company,
                job_role=job_role,
                answer=answer
            )

            st.session_state.pdf_name = (
                f"{company}_{job_role}_Interview_Report.pdf"
            )


        st.markdown(answer)


        with st.expander(
            "📚 Retrieved Knowledge Base Information"
        ):

            for source in sources:

                st.text(
                    source["text"]
                )


    # Save assistant message
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )


    # -------------------------
    # PDF
    # -------------------------

    st.session_state.pdf_data = generate_pdf(
    company=company,
    job_role=job_role,
    answer=answer
    )

    st.session_state.pdf_name = (
        f"{company}_{job_role}_Interview_Report.pdf"
    )

if st.session_state.pdf_data is not None:

    st.download_button(
        label="📄 Download Interview Report",
        data=st.session_state.pdf_data,
        file_name=st.session_state.pdf_name,
        mime="application/pdf",
        key="download_report",
        on_click="ignore"
    )