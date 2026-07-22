from indexing import get_retriever
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.load import dumps, loads
from operator import itemgetter
from langchain_core.prompts import ChatPromptTemplate


# Multi Query
template = """You are an AI language model assistant. Your task is to generate five 
different versions of the given user question to retrieve relevant documents from a vector 
database. By generating multiple perspectives on the user question, your goal is to help
the user overcome some of the limitations of the distance-based similarity search. 
Provide these alternative questions separated by newlines. Original question: {question}"""

prompt_perspectives = ChatPromptTemplate.from_template(template)

generate_queries = (
    prompt_perspectives 
    | ChatGoogleGenerativeAI(model="gemini-flash-lite-latest", temperature=0) 
    | StrOutputParser() 
    | (lambda x: x.split("\n"))
)

def get_unique_union(docs):
    # Unique union of retrieved docs
    # Flatten list of lists, convert each doc to string
    flattened_docs = [dumps(doc) for sublist in docs for doc in sublist]
    # Get unique docs
    unique_docs = list(set(flattened_docs))

    return [loads(doc) for doc in unique_docs]

if __name__ == "__main__":
    # Retrieve
    question = "What is task decomposition for LLM agents?"
    retriever = get_retriever()
    retrieval_chain = generate_queries | retriever.map() | get_unique_union
    docs = retrieval_chain.invoke({"question": question})

    # RAG
    template = """Answer the following question based on this context:

    {context}

    Question: {question}
    """

    prompt = ChatPromptTemplate.from_template(template)

    llm = ChatGoogleGenerativeAI(model="gemini-flash-lite-latest", temperature=0)
    
    final_rag_chain = (
        {"context": retrieval_chain, 
        "question": itemgetter("question")} 
        | prompt
        | llm
        | StrOutputParser()
    )

    print(final_rag_chain.invoke({"question":question}))


