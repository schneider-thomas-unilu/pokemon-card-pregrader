"""Experimental card grade from centering and visible defect deductions."""

from typing import Any


def _centering_penalty(ratio: str) -> int:
    """Convert the larger share of an opposing-margin pair into a deduction."""
    try:
        first, second = (float(value) for value in ratio.split(":"))
    except (ValueError, AttributeError):
        raise ValueError("Invalid centering ratio.")

    total = first + second
    if total <= 0:
        raise ValueError("Invalid centering ratio.")

    worst_share = max(first, second) / total * 100

    if worst_share <= 55:
        return 0
    if worst_share <= 60:
        return 1
    if worst_share <= 65:
        return 2
    if worst_share <= 70:
        return 3
    return 4


def estimate_grade(
    centering: dict[str, Any],
    vision: dict[str, Any],
) -> dict[str, Any]:
    """Calculate an experimental whole-number grade from 1 to 10."""

    grade = 10

    # Apply the larger deduction across the two centering axes.
    horizontal_penalty = _centering_penalty(
        centering["left_right_ratio"]
    )
    vertical_penalty = _centering_penalty(
        centering["top_bottom_ratio"]
    )
    centering_deduction = max(horizontal_penalty, vertical_penalty)
    grade -= centering_deduction

    # Apply severity once per defect category, even if it appears in several views.
    severity_deductions = {
        "none": 0,
        "minor": 1,
        "moderate": 2,
        "severe": 4,
    }

    defect_deductions = 0

    for item in vision["defects"].values():
        if item["present"]:
            defect_deductions += severity_deductions[item["severity"]]

    grade -= defect_deductions
    grade = max(1, min(10, round(grade)))

    return {
        "value": grade,
        "scale": "experimental_1_to_10",
        "centering_deduction": centering_deduction,
        "defect_deduction": defect_deductions,
    }
