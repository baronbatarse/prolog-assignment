
from langchain_core.documents import Document
from langchain_community.retrievers import BM25Retriever
from pathlib import Path


KB_PATH = Path(__file__).with_name("family.pl")


def load_knowledge_base():

    if not KB_PATH.exists():
        raise FileNotFoundError("family.pl was not found.")

    documents = []
    current_rule = []

    with open(KB_PATH, "r") as file:
        for line in file:

            line = line.strip()

            if not line or line.startswith("%"):
                continue

            current_rule.append(line)

            # A fact or complete rule ends with a period
            if line.endswith("."):
                content = " ".join(current_rule)

                documents.append(
                    Document(
                        page_content=content,
                        metadata={"source": "family.pl"}
                    )
                )

                current_rule = []

    return documents


def create_retriever():

    documents = load_knowledge_base()

    if not documents:
        raise ValueError("Knowledge base is empty.")

    retriever = BM25Retriever.from_documents(documents)
    retriever.k = min(5, len(documents))

    return retriever


def retrieve_context(question):

    retriever = create_retriever()
    results = retriever.invoke(question)

    print("\nRelevant Knowledge Retrieved:\n")

    for document in results:
        print("-", document.page_content)

    return results


if __name__ == "__main__":

    question = "Is John the ancestor of Charlie?"

    results = retrieve_context(question)

    print("\nRAG retrieval completed.")
    print("Documents retrieved:", len(results))
