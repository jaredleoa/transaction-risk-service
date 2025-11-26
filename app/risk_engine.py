from typing import List, Set, Tuple

from .schemas import ScoreRequest
from .observability import RISK_SCORE_HISTOGRAM, RULE_HIT_COUNTER
from .logging_config import logger


class RiskEngine:
    """
    Minimal, rule-based risk engine.
    Encapsulated so it can be swapped for a more complex engine later.
    """

    def __init__(self, high_risk_countries: Set[str], high_risk_merchants: Set[str]):
        self.high_risk_countries = {c.upper() for c in high_risk_countries}
        self.high_risk_merchants = {m.lower() for m in high_risk_merchants}

    def score(self, request: ScoreRequest) -> Tuple[float, List[str]]:
        """
        Extremely simple rule-based scoring:
        - Base score: 0.1
        - +0.3 if amount > 1000
        - +0.4 if country in high-risk
        - +0.2 if merchant in high-risk
        Score is capped at 1.0
        """
        rules_triggered: List[str] = []
        score = 0.1

        if request.amount > 1000:
            score += 0.3
            RULE_HIT_COUNTER.labels(rule_name="amount_gt_1000").inc()
            rules_triggered.append("amount_gt_1000")

        if request.country.upper() in self.high_risk_countries:
            score += 0.4
            RULE_HIT_COUNTER.labels(rule_name="high_risk_country").inc()
            rules_triggered.append("high_risk_country")

        if request.merchant.lower() in self.high_risk_merchants:
            score += 0.2
            RULE_HIT_COUNTER.labels(rule_name="high_risk_merchant").inc()
            rules_triggered.append("high_risk_merchant")

        final_score = min(score, 1.0)
        RISK_SCORE_HISTOGRAM.observe(final_score)

        logger.info(
            "risk_score_computed",
            extra={
                "amount": request.amount,
                "country": request.country,
                "merchant": request.merchant,
                "risk_score": final_score,
                "rules_triggered": rules_triggered,
            },
        )

        return final_score, rules_triggered
