import re
from fastapi import FastAPI, HTTPException

from app.data_loader import load_supplier_data
from app.retrieval import retrieve_suppliers
from app.llm import generate_answer
from app.schemas import AskRequest, AskResponse

app = FastAPI(
    title="Procurement Insight Assistant",
    description="AI-powered supplier procurement analysis",
    version="1.0.0"
)

supplier_df = load_supplier_data()


@app.get("/")
def home():
    return {"message": "Procurement Insight Assistant is running"}


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "total_suppliers": len(supplier_df)
    }


@app.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )
        # Guardrail: ISO 27001 information is unavailable.
    if re.search(
        r"\bISO\s*[- ]?\s*27001\b",
        question,
        re.IGNORECASE
    ):
        return AskResponse(
            question=question,
            answer=(
                "Insufficient information: the supplier dataset "
                "does not contain ISO 27001 certification details. "
                "I cannot verify which suppliers hold this certification."
            ),
            matched_suppliers=0,
            evidence=[],
            filters_applied=[
                "Guardrail: ISO 27001 information unavailable"
            ]
        )

    try:
        results, filters = retrieve_suppliers(
            question,
            supplier_df
        )

        evidence_df = results.copy()
        evidence_df["contract_end_date"] = (
            evidence_df["contract_end_date"].astype(str)
        )
        evidence = evidence_df.fillna("").to_dict(
            orient="records"
        )

        # Guardrail: no matching records.
        if not evidence:
            answer = (
                "Insufficient information: no matching "
                "supplier records were found in the dataset."
            )

       
        # Answer highest-risk questions directly using Python.
        elif "highest risk" in question.lower():
            highest = results.loc[
                results["risk_score"].idxmax()
            ]

            evidence_df = results.loc[[highest.name]].copy()
            evidence_df["contract_end_date"] = (
                evidence_df["contract_end_date"].astype(str)
            )
            evidence = evidence_df.fillna("").to_dict(
                orient="records"
            )

            answer = (
                f"The supplier with the highest risk score is "
                f"{highest['supplier_name']} with a risk score "
                f"of {highest['risk_score']}."
            )

        # Answer lowest-risk questions directly using Python.
        elif "lowest risk" in question.lower():
            lowest = results.loc[
                results["risk_score"].idxmin()
            ]

            evidence_df = results.loc[[lowest.name]].copy()
            evidence_df["contract_end_date"] = (
                evidence_df["contract_end_date"].astype(str)
            )
            evidence = evidence_df.fillna("").to_dict(
                orient="records"
            )

            answer = (
                f"The supplier with the lowest risk score is "
                f"{lowest['supplier_name']} with a risk score "
                f"of {lowest['risk_score']}."
            )

               # Answer expired-contract questions using Python.
        elif any(term in question.lower() for term in [
            "already expired",
            "expired contracts",
            "contracts expired",
            "past due"
        ]):
            expired_details = [
                f"{record['supplier_name']} "
                f"(ended: {record['contract_end_date']})"
                for record in evidence
            ]

            answer = (
                f"{len(evidence)} suppliers have expired contracts: "
                + "; ".join(expired_details)
            )

        # Use Ollama for other questions.
        else:
            answer = generate_answer(question, evidence)

        return AskResponse(
            question=question,
            answer=answer,
            matched_suppliers=len(evidence),
            evidence=evidence,
            filters_applied=filters
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to process question: {str(error)}"
        )
