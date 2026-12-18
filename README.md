# Procurement Insight Assistant

## 1. Project Overview

The Procurement Insight Assistant is an AI-powered application that allows users to analyze supplier information using natural-language queries. It retrieves relevant supplier records, applies structured filters, and generates evidence-based answers using a locally running Large Language Model (LLM).

## 2. Problem Statement

Procurement teams often spend time manually analyzing supplier records to identify risks, compare prices, and monitor contract expiry dates.

This project simplifies supplier analysis by allowing users to ask questions in natural language and receive relevant answers supported by actual dataset records.

## 3. Key Features

- Natural-language supplier queries.
- Supplier filtering by region and category.
- Risk score and price index analysis.
- Highest-risk and lowest-risk supplier identification.
- Contract expiry analysis.
- Evidence-based responses.
- Abstention when requested information is unavailable.
- REST API with FastAPI.
- Automated API testing using Pytest.

## 4. Technology Stack

- Python
- FastAPI
- Pandas
- Ollama
- Llama 3.2 (3B)
- Pydantic
- Pytest
- HTTPX

## 5. System Architecture

```text
User Question
     |
     v
FastAPI Endpoint
     |
     v
Query Processing
     |
     v
Structured Supplier Retrieval
     |
     v
Supplier CSV Dataset
     |
     v
Evidence Validation
     |
     v
Ollama - Llama 3.2
     |
     v
Evidence-Based Answer
     |
     v
API Response
```

## 6. Project Structure

```text
procurement assistant/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── data_loader.py
│   ├── retrieval.py
│   ├── llm.py
│   └── schemas.py
├── data/
│   └── suppliers.csv
├── tests/
│   └── test_api.py
├── docs/
├── requirements.txt
├── README.md
└── .gitignore
```

## 7. Installation and Execution

### Step 1: Create a virtual environment

```bash
python -m venv .venv
```

### Step 2: Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Download the Ollama model

```bash
ollama pull llama3.2:3b
```

Ensure Ollama is running before using the application.

### Step 5: Start the FastAPI server

```bash
uvicorn app.main:app --reload
```

### Step 6: Open API documentation

http://127.0.0.1:8000/docs

## 8. Sample Queries

1. Which supplier has the highest risk score?
2. Which supplier has the lowest risk score?
3. Find suppliers in APAC with risk scores above 7.
4. Which suppliers have already expired contracts?
5. Which suppliers have ISO 27001 certification?

## 9. Time-Range Policy

Contract expiry queries use the current system date as the reference date. Contracts with an end date earlier than the current date are considered expired. Records with missing contract dates are excluded because their expiry status cannot be verified.

## 10. Evidence and Guardrails

- Answers are based on retrieved supplier records.
- Supplier details are constructed from verified Python retrieval results.
- Unsupported certification claims are not assumed.
- If no matching records are found, the system returns an insufficient-information response.
- Evidence and applied filters are included in the API response.

## 11. Testing

Run the automated tests:

```bash
python -m pytest -v
```

**Test Result: 5 Passed**

The tests cover:
- Home endpoint.
- Health endpoint.
- Lowest-risk supplier identification.
- Highest-risk supplier identification.
- ISO 27001 information guardrail.

## 12. Model Selection

Llama 3.2 (3B) was selected through Ollama because it supports local execution without depending on external LLM APIs. Its smaller model size is suitable for development on a system with limited memory.

## 13. Future Enhancements

- Improve natural-language query understanding.
- Add supplier comparison dashboards.
- Support additional supplier risk indicators.
- Add authentication and role-based access.
- Enhance contract analysis.

## 14. AI Tools Disclosure

ChatGPT and Claude were used as AI-assisted development tools for coding guidance, debugging, documentation, and implementation support. The application was implemented and tested as part of this project.