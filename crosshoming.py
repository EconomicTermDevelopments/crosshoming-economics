"""
Crosshoming: computational implementation for platform economics analysis.

Crosshoming refers to agents simultaneously maintaining active participation on multiple competing platforms. This module provides a reproducible calculator that validates the canonical channels, normalizes each series, computes a weighted index, and supports simple counterfactual policy simulation. The design is intentionally transparent so researchers can inspect how the concept moves from definition to code. Typical uses include comparative diagnostics, notebook-based scenario testing, and integration into empirical pipelines where consistent measurement matters as much as prediction.
"""
from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

# Crosshoming channels track the observable anatomy of the canonical definition.
TERM_CHANNELS = [
    "multi_platform_participation",  # Multi platform participation captures a distinct economic channel.
    "platform_switch_frequency",  # Platform switch frequency captures a distinct economic channel.
    "portability_ease",  # Portability ease captures a distinct economic channel.
    "exclusivity_constraint",  # Exclusivity constraint mitigates exposure when it is high.
    "coordination_cost",  # Coordination cost mitigates exposure when it is high.
    "revenue_diversification",  # Revenue diversification captures a distinct economic channel.
    "lock_in_intensity",  # Lock in intensity mitigates exposure when it is high.
]

# Weighted channels preserve the repository's existing score logic.
WEIGHTED_CHANNELS = [
    "multi_platform_participation",
    "platform_switch_frequency",
    "portability_ease",
    "exclusivity_constraint",
    "coordination_cost",
    "revenue_diversification",
    "lock_in_intensity",
]

# Default weights encode the relative economic importance of each weighted channel.
DEFAULT_WEIGHTS: dict[str, float] = {
    "multi_platform_participation": 0.2,  # Multi platform participation captures a distinct economic channel.
    "platform_switch_frequency": 0.16,  # Platform switch frequency captures a distinct economic channel.
    "portability_ease": 0.14,  # Portability ease captures a distinct economic channel.
    "exclusivity_constraint": 0.14,  # Exclusivity constraint mitigates exposure when it is high.
    "coordination_cost": 0.12,  # Coordination cost mitigates exposure when it is high.
    "revenue_diversification": 0.14,  # Revenue diversification captures a distinct economic channel.
    "lock_in_intensity": 0.1,  # Lock in intensity mitigates exposure when it is high.
}


class CrosshomingCalculator:
    """
    Compute Crosshoming index scores from tabular data.

    Parameters
    ----------
    weights : dict[str, float] | None
        Optional weights overriding DEFAULT_WEIGHTS. Keys must match
        WEIGHTED_CHANNELS and values must sum to 1.0.
    """

    def __init__(self, weights: Optional[dict[str, float]] = None) -> None:
        # Alternative weights are useful for robustness checks across specifications.
        self.weights = weights or DEFAULT_WEIGHTS.copy()

        # Exact key matching prevents silent omission of economically relevant channels.
        if set(self.weights) != set(WEIGHTED_CHANNELS):
            raise ValueError(f"Weights must include exactly these channels: {WEIGHTED_CHANNELS}")

        # Unit-sum weights keep the index interpretable across datasets.
        if abs(sum(self.weights.values()) - 1.0) >= 1e-6:
            raise ValueError("Weights must sum to 1.0")

    @staticmethod
    def _normalise(series: pd.Series) -> pd.Series:
        """
        Return min-max normalized values on the unit interval.
        """
        lo = float(series.min())
        hi = float(series.max())
        if hi == lo:
            # Degenerate channels should not create spurious variation.
            return pd.Series(np.zeros(len(series)), index=series.index)
        return (series - lo) / (hi - lo)

    def calculate_crosshoming(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Compute normalized channels, composite scores, and qualitative bands.
        """
        # Full channel validation keeps the score tied to the canonical definition.
        missing = [channel for channel in TERM_CHANNELS if channel not in df.columns]
        if missing:
            raise ValueError(f"Missing Crosshoming channels: {missing}")

        out = df.copy()
        for channel in TERM_CHANNELS:
            out[f"{channel}_norm"] = self._normalise(out[channel])

        # Positive channels intensify the mechanism while negative channels offset it.
        out["crosshoming_index"] = (
            + self.weights["multi_platform_participation"] * out["multi_platform_participation_norm"]
            + self.weights["platform_switch_frequency"] * out["platform_switch_frequency_norm"]
            + self.weights["portability_ease"] * out["portability_ease_norm"]
            + self.weights["revenue_diversification"] * out["revenue_diversification_norm"]
            + self.weights["exclusivity_constraint"] * (1.0 - out["exclusivity_constraint_norm"])
            + self.weights["coordination_cost"] * (1.0 - out["coordination_cost_norm"])
            + self.weights["lock_in_intensity"] * (1.0 - out["lock_in_intensity_norm"])
        )

        # Three bands keep the metric usable in audits, papers, and dashboards.
        out["crosshoming_band"] = pd.cut(
            out["crosshoming_index"],
            bins=[-np.inf, 0.33, 0.66, np.inf],
            labels=["low", "moderate", "high"],
        )
        return out

    def simulate_policy(self, df: pd.DataFrame, channel: str, reduction: float = 0.2) -> pd.DataFrame:
        """
        Simulate a policy shock that reduces one observed channel.
        """
        if channel not in TERM_CHANNELS:
            raise ValueError(f"Unknown Crosshoming channel: {channel}")
        if reduction < 0.0 or reduction > 1.0:
            raise ValueError("reduction must be between 0.0 and 1.0")

        # Counterfactual shocks translate reforms into score movements.
        df_policy = df.copy()
        df_policy[channel] = df_policy[channel] * (1 - reduction)
        return self.calculate_crosshoming(df_policy)


if __name__ == "__main__":
    sample = pd.read_csv("crosshoming_dataset.csv")
    calc = CrosshomingCalculator()
    print(calc.calculate_crosshoming(sample)[["crosshoming_index", "crosshoming_band"]].head(10).to_string(index=False))

    scenario = calc.simulate_policy(sample, channel="multi_platform_participation", reduction=0.15)
    print("\nPolicy Scenario Mean Index:")
    print(float(scenario["crosshoming_index"].mean()))
