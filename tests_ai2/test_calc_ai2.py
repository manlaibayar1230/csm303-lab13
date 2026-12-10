"""Тестүүд calc.py модулийн спецификаци (docstring) дээр тулгуурлан бичигдсэн."""

import pytest

import calc


# ---------------------------------------------------------------------------
# letter_grade
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "score, expected",
    [
        (100, "A"),
        (95, "A"),
        (90, "A"),
        (89.99, "B"),
        (80, "B"),
        (79.99, "C"),
        (70, "C"),
        (69.99, "D"),
        (60, "D"),
        (59.99, "F"),
        (0, "F"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, -1, 100.01, 101, 250])
def test_letter_grade_out_of_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ---------------------------------------------------------------------------
# gpa
# ---------------------------------------------------------------------------

def test_gpa_all_a_is_four():
    assert calc.gpa([95, 100, 90]) == pytest.approx(4.0)


@pytest.mark.parametrize(
    "scores, expected",
    [
        ([85], 3.0),                       # ганц B
        ([95, 85], 3.5),                   # A, B
        ([95, 75, 65, 50], 1.75),          # A, C, D, F -> (4+2+1+0)/4
        ([50, 50], 0.0),                   # F, F
        ([90, 80, 70, 60], 2.5),           # A, B, C, D -> (4+3+2+1)/4
        ([59.99, 90], 2.0),                # F, A -> (0+4)/2
    ],
)
def test_gpa_mean_of_points(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


def test_gpa_empty_list_raises():
    with pytest.raises(ValueError):
        calc.gpa([])


@pytest.mark.parametrize("scores", [[101], [50, -1], [90, 100.5]])
def test_gpa_invalid_score_raises(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


# ---------------------------------------------------------------------------
# scholarship
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        # 100: gpa >= 3.8 ба credits >= 15
        (3.8, 15, 100),
        (4.0, 20, 100),
        # 70: gpa >= 3.4 ба credits >= 12
        (3.8, 14, 70),
        (3.79, 15, 70),
        (3.4, 12, 70),
        # 50: gpa >= 3.0
        (3.39, 20, 50),
        (3.0, 0, 50),
        (4.0, 11, 50),
        (3.8, 11, 50),
        # 0: бусад
        (2.99, 20, 0),
        (0, 0, 0),
        (1.5, 30, 0),
    ],
)
def test_scholarship_tiers(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(4.0, 30), (3.8, 15), (3.5, 12), (3.0, 0), (0, 0)],
)
def test_scholarship_violation_always_zero(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize(
    "gpa_val, credits",
    [(-0.1, 10), (4.1, 10), (5, 10), (3.0, -1)],
)
def test_scholarship_invalid_input_raises(gpa_val, credits):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, False)


# ---------------------------------------------------------------------------
# total_score
# ---------------------------------------------------------------------------

def test_total_score_maximum_is_100():
    assert calc.total_score(10, 40, 10, 10, 30) == 100


def test_total_score_minimum_is_0():
    assert calc.total_score(0, 0, 0, 0, 0) == 0


def test_total_score_typical_sum():
    assert calc.total_score(8, 35, 9, 7, 25) == 84


@pytest.mark.parametrize(
    "args",
    [
        (10, 40, 10, 10, 30),
        (0, 0, 0, 0, 0),
        (10, 0, 0, 0, 30),
        (0, 40, 10, 10, 0),
        (5, 20, 5, 5, 15),
    ],
)
def test_total_score_result_within_0_100(args):
    assert 0 <= calc.total_score(*args) <= 100


@pytest.mark.parametrize(
    "args, bad_index",
    [
        ((11, 40, 10, 10, 30), 0),   # ирц > 10
        ((-1, 40, 10, 10, 30), 0),   # ирц < 0
        pytest.param((10, 41, 10, 10, 30), 1, marks=pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab>50 шалгадаг, спец 0-40")),   # лаб > 40
        ((10, -1, 10, 10, 30), 1),   # лаб < 0
        ((10, 40, 11, 10, 30), 2),   # сорил1 > 10
        ((10, 40, -1, 10, 30), 2),   # сорил1 < 0
        ((10, 40, 10, 11, 30), 3),   # сорил2 > 10
        ((10, 40, 10, -1, 30), 3),   # сорил2 < 0
        ((10, 40, 10, 10, 31), 4),   # шалгалт > 30
        ((10, 40, 10, 10, -1), 4),   # шалгалт < 0
    ],
)
def test_total_score_component_out_of_range_raises(args, bad_index):
    # Засвар: AI bad_index-ийг ашиглаагүй байсан. Бусад талбар бүгд хүчинтэйг шалгаж утга оруулав.
    others = [v for i, v in enumerate(args) if i != bad_index]
    assert all(v >= 0 for v in others)
    with pytest.raises(ValueError):
        calc.total_score(*args)


@pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab>50 шалгадаг, спец 0-40")
@pytest.mark.parametrize("lab", [41, 45, 50])
def test_total_score_lab_above_40_raises(lab):
    # Спецификаци: лаб 0-40 хооронд, бусад бол ValueError.
    with pytest.raises(ValueError):
        calc.total_score(10, lab, 10, 10, 30)


@pytest.mark.parametrize("lab", [40, 39.5, 0])
def test_total_score_lab_at_or_below_40_accepted(lab):
    result = calc.total_score(10, lab, 10, 10, 30)
    assert 0 <= result <= 100


# --- Давталт 1 ---

@pytest.mark.parametrize("lab", [51, 60])
def test_total_score_lab_above_50_raises(lab):
    # Мутант lab > 51 алдаа: lab=51 нь хүлээн авагдахгүй байх ёстой.
    with pytest.raises(ValueError):
        calc.total_score(10, lab, 10, 10, 30)


@pytest.mark.parametrize(
    "args, bad_index",
    [
        ((10.01, 40, 10, 10, 30), 0),   # ирц 10 дээш бутархай
        pytest.param((10, 40.01, 10, 10, 30), 1, marks=pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab>50 шалгадаг, спец 0-40")),   # лаб 40 дээш бутархай
        ((10, 40, 10.01, 10, 30), 2),   # сорил1 10 дээш бутархай
        ((10, 40, 10, 10.01, 30), 3),   # сорил2 10 дээш бутархай
        ((10, 40, 10, 10, 30.01), 4),   # шалгалт 30 дээш бутархай
        ((-0.01, 40, 10, 10, 30), 0),   # ирц -0.01
        ((10, -0.01, 10, 10, 30), 1),   # лаб -0.01
        ((10, 40, -0.01, 10, 30), 2),   # сорил1 -0.01
        ((10, 40, 10, -0.01, 30), 3),   # сорил2 -0.01
        ((10, 40, 10, 10, -0.01), 4),   # шалгалт -0.01
    ],
)
def test_total_score_fractional_just_outside_range_raises(args, bad_index):
    # Засвар: AI bad_index-ийг дахин ашиглаагүй байсан (давталт 1-д ижил алдаа давтагдсан).
    assert all(v >= 0 for i, v in enumerate(args) if i != bad_index)
    with pytest.raises(ValueError):
        calc.total_score(*args)


@pytest.mark.parametrize(
    "args",
    [
        (9.99, 40, 10, 10, 30),   # ирц 10-аас доош
        (10, 39.99, 10, 10, 30),  # лаб 40-өөс доош
        (10, 40, 9.99, 10, 30),   # сорил1 10-аас доош
        (10, 40, 10, 9.99, 30),   # сорил2 10-аас доош
        (10, 40, 10, 10, 29.99),  # шалгалт 30-аас доош
        (0.01, 0.01, 0.01, 0.01, 0.01),  # бүх талбар доод заагаас дээш
    ],
)
def test_total_score_fractional_just_inside_range_accepted(args):
    result = calc.total_score(*args)
    assert 0 <= result <= 100
