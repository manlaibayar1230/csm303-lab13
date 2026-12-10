"""Spec-based pytest tests for calc.py (derived from the module docstring)."""
import pytest

import calc


# ---------------------------------------------------------------- letter_grade
@pytest.mark.parametrize(
    "score, expected",
    [
        (100, "A"),
        (95, "A"),
        (90, "A"),
        (89.99, "B"),
        (85, "B"),
        (80, "B"),
        (79.99, "C"),
        (75, "C"),
        (70, "C"),
        (69.99, "D"),
        (65, "D"),
        (60, "D"),
        (59.99, "F"),
        (30, "F"),
        (0.01, "F"),
        (0, "F"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, -1, -100, 100.01, 101, 1000])
def test_letter_grade_out_of_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ------------------------------------------------------------------------ gpa
@pytest.mark.parametrize(
    "scores, expected",
    [
        ([100], 4.0),
        ([90], 4.0),
        ([89.99], 3.0),
        ([80], 3.0),
        ([70], 2.0),
        ([60], 1.0),
        ([59.99], 0.0),
        ([0], 0.0),
        ([95, 85], 3.5),
        ([95, 85, 75, 65, 55], 2.0),
        ([90, 90, 90, 59], 3.0),
        ([100, 0], 2.0),
        ([0, 0, 0], 0.0),
    ],
)
def test_gpa_values(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


def test_gpa_result_in_range():
    result = calc.gpa([100, 85, 72, 61, 10])
    assert 0 <= result <= 4


def test_gpa_accepts_tuple():
    assert calc.gpa((90, 80)) == pytest.approx(3.5)


def test_gpa_empty_list_raises():
    with pytest.raises(ValueError):
        calc.gpa([])


@pytest.mark.parametrize("scores", [[90, -1], [101], [50, 100.5, 70]])
def test_gpa_invalid_score_raises(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


# ---------------------------------------------------------------- scholarship
@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        # 100% tier
        (4.0, 15, 100),
        (3.8, 15, 100),
        (3.9, 30, 100),
        # 70% tier
        (3.8, 14, 70),
        (3.79, 15, 70),
        (3.4, 12, 70),
        (3.6, 20, 70),
        # 50% tier
        (3.4, 11, 50),
        (3.39, 12, 50),
        (3.8, 11, 50),
        (3.0, 0, 50),
        (3.0, 100, 50),
        (4.0, 0, 50),
        # nothing
        (2.99, 15, 0),
        (2.0, 20, 0),
        (0, 0, 0),
    ],
)
def test_scholarship_tiers(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(4.0, 30), (3.8, 15), (3.4, 12), (3.0, 0), (0, 0)],
)
def test_scholarship_violation_always_zero(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(-0.01, 15), (-1, 15), (4.01, 15), (5, 20), (3.5, -1), (3.9, -0.5)],
)
def test_scholarship_invalid_input_raises(gpa_val, credits):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, False)


# ---------------------------------------------------------------- total_score
@pytest.mark.parametrize(
    "att, lab, q1, q2, exam, expected",
    [
        (0, 0, 0, 0, 0, 0),
        (10, 40, 10, 10, 30, 100),
        (5, 20, 5, 5, 15, 50),
        (10, 0, 0, 0, 0, 10),
        (0, 40, 0, 0, 0, 40),
        (0, 0, 10, 0, 0, 10),
        (0, 0, 0, 10, 0, 10),
        (0, 0, 0, 0, 30, 30),
        (8.5, 35.5, 7, 9, 25, 85),
    ],
)
def test_total_score_valid(att, lab, q1, q2, exam, expected):
    assert calc.total_score(att, lab, q1, q2, exam) == pytest.approx(expected)


@pytest.mark.parametrize(
    "att, lab, q1, q2, exam",
    [
        # attendance 0-10
        (-1, 20, 5, 5, 15),
        (-0.01, 20, 5, 5, 15),
        (10.01, 20, 5, 5, 15),
        (11, 20, 5, 5, 15),
        # lab 0-40
        (5, -1, 5, 5, 15),
        (5, -0.01, 5, 5, 15),
        pytest.param(5, 40.01, 5, 5, 15, marks=pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab>50 шалгадаг, спец 0-40")),
        pytest.param(5, 41, 5, 5, 15, marks=pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab>50 шалгадаг, спец 0-40")),
        pytest.param(5, 45, 5, 5, 15, marks=pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab>50 шалгадаг, спец 0-40")),
        pytest.param(5, 50, 5, 5, 15, marks=pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab>50 шалгадаг, спец 0-40")),
        (5, 51, 5, 5, 15),
        # quiz1 0-10
        (5, 20, -1, 5, 15),
        (5, 20, 11, 5, 15),
        (5, 20, 10.01, 5, 15),
        # quiz2 0-10
        (5, 20, 5, -1, 15),
        (5, 20, 5, 11, 15),
        (5, 20, 5, 10.01, 15),
        # exam 0-30
        (5, 20, 5, 5, -1),
        (5, 20, 5, 5, 30.01),
        (5, 20, 5, 5, 31),
    ],
)
def test_total_score_out_of_range_raises(att, lab, q1, q2, exam):
    with pytest.raises(ValueError):
        calc.total_score(att, lab, q1, q2, exam)


@pytest.mark.parametrize(
    "att, lab, q1, q2, exam",
    [
        (10, 40, 10, 10, 30),
        pytest.param(10, 45, 10, 10, 30, marks=pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab>50 шалгадаг, спец 0-40")),
        pytest.param(10, 50, 10, 10, 30, marks=pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab>50 шалгадаг, спец 0-40")),
        pytest.param(0, 50, 0, 0, 0, marks=pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab>50 шалгадаг, спец 0-40")),
    ],
)
def test_total_score_never_exceeds_100(att, lab, q1, q2, exam):
    """Spec: result is ALWAYS within 0-100; out-of-range inputs must raise instead."""
    try:
        result = calc.total_score(att, lab, q1, q2, exam)
    except ValueError:
        return
    assert 0 <= result <= 100
    assert lab <= 40
