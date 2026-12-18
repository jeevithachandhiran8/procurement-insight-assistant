
import re
import pandas as pd


def retrieve_suppliers(question: str, df: pd.DataFrame):
    """
    Retrieve supplier records using structured filters.
    Returns matching records and a retrieval explanation.
    """

    results = df.copy()
    query = question.lower()
    filters_applied = []

    # 1. Filter by region
    regions = [
        "APAC",
        "EMEA",
        "North America",
        "South America",
    ]

    for region in regions:
        if region.lower() in query:
            results = results[
                results["region"].str.lower() == region.lower()
            ]
            filters_applied.append(f"Region: {region}")
            break

    # 2. Filter by category
    categories = df["category"].dropna().unique()

    for category in categories:
        if category.lower() in query:
            results = results[
                results["category"].str.lower() == category.lower()
            ]
            filters_applied.append(f"Category: {category}")
            break

    # 3. Filter by risk score
    risk_match = re.search(
        r"risk(?: score)?\s*(above|over|greater than|below|under|less than)\s*(\d+(?:\.\d+)?)",
        query
    )

    if risk_match:
        operator = risk_match.group(1)
        value = float(risk_match.group(2))

        if operator in ["above", "over", "greater than"]:
            results = results[results["risk_score"] > value]
        else:
            results = results[results["risk_score"] < value]

        filters_applied.append(f"Risk score {operator} {value}")

    # 4. Filter by price index
    price_match = re.search(
        r"price(?: index)?\s*(above|over|greater than|below|under|less than)\s*(\d+(?:\.\d+)?)",
        query
    )

    if price_match:
        operator = price_match.group(1)
        value = float(price_match.group(2))

        if operator in ["above", "over", "greater than"]:
            results = results[results["price_index"] > value]
        else:
            results = results[results["price_index"] < value]

        filters_applied.append(f"Price index {operator} {value}")

    # 5. Sort by lowest or highest price
    if any(word in query for word in ["cheapest", "lowest price", "lowest-priced"]):
        results = results.sort_values("price_index", ascending=True)
        filters_applied.append("Sorted by lowest price index")

    elif any(word in query for word in ["most expensive", "highest price", "highest-priced"]):
        results = results.sort_values("price_index", ascending=False)
        filters_applied.append("Sorted by highest price index")

    # 6. Sort by risk
    if "highest risk" in query or "riskiest" in query:
        results = results.sort_values("risk_score", ascending=False)
        filters_applied.append("Sorted by highest risk")

    elif "lowest risk" in query or "safest" in query:
        results = results.sort_values("risk_score", ascending=True)
        filters_applied.append("Sorted by lowest risk")

    
    # Contract expiry date filtering
    today = pd.Timestamp.today().normalize()

    # Find contracts that have already expired.
    if any(term in query for term in [
        "already expired",
        "expired contracts",
        "contracts expired",
        "past due"
    ]):
        contract_dates = pd.to_datetime(
            results["contract_end_date"],
            errors="coerce"
        )

        results = results[
            contract_dates.notna() &
            (contract_dates < today)
        ]

        filters_applied.append(
            "Contract end date: Already expired"
        )

    # Find contracts expiring within the next N months.
    else:
        date_match = re.search(
            r"next\s+(\d+)\s+months?",
            query
        )

        if date_match:
            months = int(date_match.group(1))
            end_date = today + pd.DateOffset(months=months)

            contract_dates = pd.to_datetime(
                results["contract_end_date"],
                errors="coerce"
            )

            results = results[
                contract_dates.notna() &
                (contract_dates >= today) &
                (contract_dates <= end_date)
            ]

            filters_applied.append(
                f"Contracts expiring from {today.date()} "
                f"to {end_date.date()}"
            )
    
    # Contract expiry date filtering
    today = pd.Timestamp.today().normalize()

    # Find contracts that have already expired.
    if any(term in query for term in [
        "already expired",
        "expired contracts",
        "contracts expired",
        "past due"
    ]):
        contract_dates = pd.to_datetime(
            results["contract_end_date"],
            errors="coerce"
        )

        results = results[
            contract_dates.notna() &
            (contract_dates < today)
        ]

        filters_applied.append(
            "Contract end date: Already expired"
        )

    # Find contracts expiring within the next N months.
    else:
        date_match = re.search(
            r"next\s+(\d+)\s+months?",
            query
        )

        if date_match:
            months = int(date_match.group(1))
            end_date = today + pd.DateOffset(months=months)

            contract_dates = pd.to_datetime(
                results["contract_end_date"],
                errors="coerce"
            )

            results = results[
                contract_dates.notna() &
                (contract_dates >= today) &
                (contract_dates <= end_date)
            ]

            filters_applied.append(
                f"Contracts expiring from {today.date()} "
                f"to {end_date.date()}"
            )



    return results, filters_applied
