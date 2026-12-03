
import re

from backward_chaining import kb, backward_chain_with_trace
from rag_retriever import retrieve_context


def translate_question(question):
    """Convert a natural-language question into a logical query."""

    question = question.lower().strip()

    relationship_words = {
        "parent": "parent",
        "grandparent": "grandparent",
        "ancestor": "ancestor",
        "descendant": "descendant",
        "mother": "mother",
        "father": "father",
        "sibling": "sibling",
        "grandmother": "grandmother",
        "grandfather": "grandfather"
    }

    # Example: Is John an ancestor of Charlie?
    match = re.search(
        r"is\s+(\w+)\s+(?:a|an|the)?\s*"
        r"(parent|grandparent|ancestor|descendant|mother|father|"
        r"sibling|grandmother|grandfather)\s+of\s+(\w+)",
        question
    )

    if match:
        person1, relationship, person2 = match.groups()
        return (
            relationship_words[relationship],
            person1,
            person2
        )

    # Example: Are Alice and Bob siblings?
    match = re.search(
        r"are\s+(\w+)\s+and\s+(\w+)\s+siblings",
        question
    )

    if match:
        person1, person2 = match.groups()
        return ("sibling", person1, person2)

    # Example: Is Charlie John's descendant?
    match = re.search(
        r"is\s+(\w+)\s+(\w+)'s\s+"
        r"(parent|grandparent|ancestor|descendant|mother|father|"
        r"sibling|grandmother|grandfather)",
        question
    )

    if match:
        person1, person2, relationship = match.groups()
        return (relationship, person1, person2)

    raise ValueError(
        "Question format not recognized. Try: "
        "'Is John an ancestor of Charlie?'"
    )


def answer_question(question):
    print("\n" + "=" * 55)
    print("LANGCHAIN LOGICAL INFERENCE ENGINE")
    print("=" * 55)

    print("\nQuestion:", question)

    # STEP 1: Retrieve relevant knowledge using LangChain
    print("\nSTEP 1: RAG RETRIEVAL")

    retrieved_documents = retrieve_context(question)

    print("\nRetrieved", len(retrieved_documents), "documents.")

    # STEP 2: Translate the question into a logical query
    print("\nSTEP 2: QUESTION TRANSLATION")

    query = translate_question(question)

    print("Logical Query:", query)

    # STEP 3: Run backward chaining
    print("\nSTEP 3: LOGICAL INFERENCE")

    result, trace = backward_chain_with_trace(kb, query)

    # STEP 4: Display the proof
    print("\nSTEP 4: INFERENCE TRACE")

    if trace:
        for number, step in enumerate(trace, start=1):
            print(f"{number}. {step}")
    else:
        print("No successful deduction was found.")

    # FINAL RESULT
    print("\n" + "=" * 55)
    print("FINAL ANSWER:", "TRUE" if result else "FALSE")

    if not result:
        print("The knowledge base could not prove this query.")

    print("=" * 55)

    return result


if __name__ == "__main__":

    question = "Is John an ancestor of Charlie?"

    answer_question(question)
