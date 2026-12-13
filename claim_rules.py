"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    return " ".join(vendor.split()).upper()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    grade = claim["grade"]
    amount = claim["amount"]
    limit = rules["meal_limit"].get(grade)
    fin_001_passed = limit is not None and amount <= limit
    fin_001_checked = (
        f"amount {amount} <= limit {limit} for grade {grade!r}"
        if limit is not None
        else f"no meal limit configured for grade {grade!r}"
    )

    expense_dt = date.fromisoformat(claim["expense_date"])
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_dt).days
    fin_003_passed = age_days <= max_age_days
    fin_003_checked = f"expense age {age_days} days <= {max_age_days} days (date {expense_dt.isoformat()} vs today {today.isoformat()})"

    seen_claims = {
        (_normalize_vendor(c["vendor"]), date.fromisoformat(c["expense_date"]))
        for c in earlier_claims
    }
    norm_vendor = _normalize_vendor(claim["vendor"])
    fin_008_passed = (norm_vendor, expense_dt) not in seen_claims
    fin_008_checked = f"({norm_vendor!r}, {expense_dt.isoformat()}) not in {len(seen_claims)} earlier claims"

    if not fin_008_passed:
        decision, decided_by = "refused", "FIN-008"
    elif not fin_003_passed:
        decision, decided_by = "refused", "FIN-003"
    elif fin_001_passed:
        decision, decided_by = "approved", "AUTO-001"
    else:
        decision, decided_by = "manager_review", ""

    checks = [
        {"rule_id": "FIN-001", "name": "meal limit", "checked": fin_001_checked, "passed": fin_001_passed},
        {"rule_id": "FIN-003", "name": "deadline", "checked": fin_003_checked, "passed": fin_003_passed},
        {"rule_id": "FIN-008", "name": "duplicate", "checked": fin_008_checked, "passed": fin_008_passed},
    ]

    return {"decision": decision, "decided_by": decided_by, "checks": checks}
