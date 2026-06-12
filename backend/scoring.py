"""
Complexity Scoring Module for IQ-EQ Pricing Copilot.

Implements the deterministic complexity scoring formula from Section 4 of the spec.
Each mandate receives a score from 0 to 100 based on weighted components:
  - AUM tier (max 20)
  - Share classes (max 20)
  - Regulatory scope (max 24)
  - Domicile loading (max 8)
  - Service bundle (max 15)
  - Currency count (max 9)
  - Investor base (max 4)
Total raw max = 100.
"""


def compute_complexity_score(mandate: dict) -> int:
    """
    Compute a deterministic complexity score (0-100) for a mandate.

    Args:
        mandate: Dictionary with mandate fields including aum_usd_m, share_classes,
                 regulatory_scope, domicile, services, currency_count, investor_base.

    Returns:
        Integer complexity score between 0 and 100.
    """
    score = 0

    # --- AUM tier (max 20 points) ---
    aum = float(mandate.get("aum_usd_m", 0))
    if aum < 100:
        score += 0
    elif aum <= 300:
        score += 5
    elif aum <= 600:
        score += 10
    elif aum <= 1500:
        score += 15
    else:
        score += 20 - 5  # volume discount above $1.5B

    # --- Share classes (max 20 points) ---
    share_classes = int(mandate.get("share_classes", 1))
    if share_classes == 1:
        score += 0
    elif share_classes == 2:
        score += 5
    elif share_classes == 3:
        score += 10
    elif share_classes == 4:
        score += 15
    else:  # 5+
        score += 20

    # --- Regulatory scope (max 24 points, +4 per regulation) ---
    reg_scope = mandate.get("regulatory_scope", "")
    if isinstance(reg_scope, str) and reg_scope.strip():
        regulations = [r.strip() for r in reg_scope.split(",") if r.strip()]
        score += min(len(regulations) * 4, 24)

    # --- Domicile loading (max 8 points) ---
    domicile = str(mandate.get("domicile", "")).strip()
    domicile_scores = {
        "Luxembourg": 8,
        "Ireland": 6,
        "Jersey": 5,
        "Cayman": 4,
    }
    score += domicile_scores.get(domicile, 3)

    # --- Service bundle (max 15 points, +3 per service) ---
    services = mandate.get("services", "")
    if isinstance(services, str) and services.strip():
        service_list = [s.strip() for s in services.split(",") if s.strip()]
        score += min(len(service_list) * 3, 15)

    # --- Currency count (max 9 points) ---
    currency_count = int(mandate.get("currency_count", 1))
    if currency_count == 1:
        score += 0
    elif currency_count == 2:
        score += 3
    elif currency_count == 3:
        score += 6
    else:  # 4+
        score += 9

    # --- Investor base (max 4 points) ---
    investor_base = str(mandate.get("investor_base", "")).strip()
    investor_scores = {
        "Institutional EU": 4,
        "Global": 4,
        "Institutional US": 3,
        "Family Office": 2,
    }
    score += investor_scores.get(investor_base, 2)

    return min(score, 100)
