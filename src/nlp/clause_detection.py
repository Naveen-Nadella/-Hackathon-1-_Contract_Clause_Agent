def detect_clauses(text):
    """
    Detect clauses in a contract by scanning each line for known clause types.
    Lines without known keywords are still included with a default 'low' risk.
    """
    clause_types = ["payment", "penalty", "SLA", "confidentiality"]
    results = []

    for line in text.split('\n'):
        line_clean = line.strip()
        if not line_clean:
            continue  # skip blank lines

        matched = False
        for ctype in clause_types:
            if ctype.lower() in line_clean.lower():
                results.append({"clause": line_clean, "type": ctype, "risk": "low"})
                matched = True
                break

        # include other clauses too
        if not matched:
            results.append({"clause": line_clean, "type": "general", "risk": "low"})

    return results
