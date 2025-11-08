def score_clauses(clauses):
    risk_keywords = {
        "high": [
            "penalty", "termination", "unilateral change", "liquidated damages",
            "breach of contract", "indemnify", "indemnification", "hold harmless",
            "non-compete", "litigation", "arbitration", "governing law",
            "non-performance", "forfeiture", "legal liability", "seizure",
            "warranty disclaimer", "intellectual property infringement",
            "loss of rights", "cancellation without cause", "fine",
            "unauthorized disclosure", "compliance violation"
        ],
        "medium": [
            "late payment", "delay", "grace period", "credit risk",
            "scope change", "service downtime", "cost overrun",
            "renewal clause", "price adjustment", "performance issues",
            "force majeure", "delivery delay", "dependency risk",
            "limited liability", "data retention", "payment dispute",
            "change request", "subcontracting", "audit requirement"
        ],
        "low": [
            "confidentiality", "SLA", "privacy", "data protection",
            "service level", "maintenance", "support", "notice period",
            "training", "documentation", "acceptance criteria",
            "governing terms", "insurance", "reporting",
            "intellectual property ownership", "non-solicitation",
            "good faith", "limitation of use"
        ]
    }

    for clause in clauses:
        clause_lower = clause["clause"].lower()
        clause["risk"] = "low"
        for risk, keywords in risk_keywords.items():
            if any(k in clause_lower for k in keywords):
                clause["risk"] = risk
                break
    return clauses

def highlight_clauses(clauses):
    highlights = []
    for clause in clauses:
        risk = clause["risk"]
        highlights.append((clause["clause"], risk.capitalize()))
    return highlights
