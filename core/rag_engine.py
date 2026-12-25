
from core.llm import get_llm
from core.vector_store import (
    build_vector_store,
    get_retriever
)

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough


def format_docs(docs):

    return "\n\n".join(
        doc.page_content for doc in docs
    )

def create_rag_chain(vector_store, output_language="English"):
    retriever = get_retriever(vector_store, k=4)
    llm = get_llm()

    prompt = ChatPromptTemplate.from_template(
        """
        You are an AI assistant answering questions about a video.

        Answer the user's question using only the provided video context.
        Respond in {output_language}.
        Do not invent information.
        If the answer is not available in the context, clearly say so.

        Video context:
        {context}

        User question:
        {question}

        Answer:
        """
    )

    # Supply output_language when creating the prompt.
    prompt = prompt.partial(output_language=output_language)

    rag_chain = (
        {
            "context": retriever | format_docs,
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return rag_chain


def build_rag_chain(transcript, output_language="English"):

    vector_store = build_vector_store(transcript)

    return create_rag_chain(
        vector_store,
        output_language
    )


def ask_question(rag_chain, question):

    return rag_chain.invoke(question)
