"""Compatibility wrapper for the project scheme matcher module."""

from scheme_matcher import (
    ADDITIONAL,
    ELIGIBLE,
    NOT_ELIGIBLE,
    CONDITION_LABELS,
    FAIL,
    PASS,
    UNKNOWN,
    _ORDER,
    _c,
    evaluate_scheme,
    group_results,
    match_schemes,
)

__all__ = [
    "ADDITIONAL",
    "ELIGIBLE",
    "NOT_ELIGIBLE",
    "CONDITION_LABELS",
    "FAIL",
    "PASS",
    "UNKNOWN",
    "_ORDER",
    "_c",
    "evaluate_scheme",
    "group_results",
    "match_schemes",
]
