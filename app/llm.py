
import ollama


MODEL_NAME = "llama3.2:3b"


def generate_answer(question: str, supplier_records: list):
    """
    Generate a grounded answer while preserving
    every supplier returned by retrieval.
    """

    if not supplier_records:
        return (
            "Insufficient information: no matching supplier "
            "records were found in the dataset."
        )

    # Python creates the complete factual evidence.
    supplier_details = []

    for record in supplier_records:
        supplier_details.append(
            f"- {record['supplier_name']}: "
            f"Category={record['category']}, "
            f"Region={record['region']}, "
            f"Risk Score={record['risk_score']}, "
            f"Price Index={record['price_index']}, "
            f"Contract End Date={record['contract_end_date']}, "
            f"Notes={record['notes']}"
        )

    factual_answer = "\n".join(supplier_details)

    # LLM provides a short explanation.
    prompt = f"""
You are a Procurement Insight Assistant.

User question: {question}

The following supplier records have already been verified
by the Python retrieval system:

{factual_answer}

Explain these results in one short introductory sentence.
Do not remove, change, or invent any supplier information.
"""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0}
    )

    introduction = response["message"]["content"].strip()

    # Append the complete Python-generated evidence.
    return (
        introduction
        + "\n\nVerified supplier records:\n"
        + factual_answer
    )
