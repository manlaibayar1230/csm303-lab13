
import pytest
import calc


# ==========================================
# letter_grade() тестүүд
# ==========================================

@pytest.mark.parametrize(
    "score, expected",
    [
        (0, "F"),
        (59.99, "F"),
        (60, "D"),
        (69.99, "D"),
        (70, "C"),
        (79.99, "C"),
        (80, "B"),
        (89.99, "B"),
        (90, "A"),
        (100, "A"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-1, -0.01, 100.01, 101])
def test_letter_grade_invalid_scores(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ==========================================
# gpa() тестүүд
# ==========================================

@pytest.mark.parametrize(
    "scores, expected",
    [
        ([90], 4.0),
        ([80], 3.0),
        ([70], 2.0),
        ([60], 1.0),
        ([0], 0.0),
        ([90, 80], 3.5),
        ([90, 80, 70, 60, 50], 2.0),
        ([100, 100, 100], 4.0),
        ([0, 0, 0], 0.0),
    ],
)
def test_gpa_calculation(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


@pytest.mark.parametrize(
    "scores",
    [
        [],
        [-1],
        [101],
        [90, -1],
        [80, 101],
    ],
)
def test_gpa_invalid_scores(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


def test_gpa_mixed_scores():
    scores = [95, 85, 75, 65, 55]
    assert calc.gpa(scores) == pytest.approx(2.0)


# ==========================================
# scholarship() тестүүд
# ==========================================

@pytest.mark.parametrize(
    "gpa_val, credits, violation, expected",
    [
        # GPA болон кредитийн үндсэн заагууд
        (3.8, 15, False, 100),
        (4.0, 15, False, 100),
        (3.8, 14, False, 70),
        (3.79, 15, False, 70),
        (3.4, 12, False, 70),
        (3.4, 11, False, 50),
        (3.39, 12, False, 50),
        (3.0, 0, False, 50),
        (2.99, 20, False, 0),
        (0, 0, False, 0),

        # Зөрчилтэй үед тэтгэлэг олгохгүй
        (4.0, 20, True, 0),
        (3.8, 15, True, 0),
        (3.4, 12, True, 0),
        (3.0, 15, True, 0),
    ],
)
def test_scholarship_calculation(
    gpa_val, credits, violation, expected
):
    assert calc.scholarship(
        gpa_val, credits, violation
    ) == expected


@pytest.mark.parametrize(
    "gpa_val, credits",
    [
        (-0.01, 15),
        (4.01, 15),
        (-1, 0),
        (5, 20),
        (3.5, -1),
        (4.0, -10),
    ],
)
def test_scholarship_invalid_inputs(gpa_val, credits):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, False)


@pytest.mark.parametrize(
    "gpa_val, credits, expected",
    [
        (0, 0, 0),
        (4, 0, 50),
        (4, 12, 70),
        (4, 15, 100),
    ],
)
def test_scholarship_extreme_boundaries(
    gpa_val, credits, expected
):
    assert calc.scholarship(
        gpa_val, credits, False
    ) == expected


# ==========================================
# total_score() тестүүд
# ==========================================

@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam, expected",
    [
        (0, 0, 0, 0, 0, 0),
        (10, 40, 10, 10, 30, 100),
        (10, 0, 0, 0, 0, 10),
        (0, 40, 0, 0, 0, 40),
        (0, 0, 10, 0, 0, 10),
        (0, 0, 0, 10, 0, 10),
        (0, 0, 0, 0, 30, 30),
        (5, 20, 5, 5, 15, 50),
        (10, 40, 10, 10, 29, 99),
    ],
)
def test_total_score_calculation(
    att, lab, quiz1, quiz2, exam, expected
):
    result = calc.total_score(
        att, lab, quiz1, quiz2, exam
    )
    assert result == expected
    assert 0 <= result <= 100


@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam",
    [
        (-1, 20, 5, 5, 15),
        (11, 20, 5, 5, 15),
        (0, -1, 5, 5, 15),
        pytest.param(0, 41, 5, 5, 15, marks=pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab>50 шалгадаг, спец 0-40")),
        (0, 20, -1, 5, 15),
        (0, 20, 11, 5, 15),
        (0, 20, 5, -1, 15),
        (0, 20, 5, 11, 15),
        (0, 20, 5, 5, -1),
        (0, 20, 5, 5, 31),
    ],
)
def test_total_score_invalid_inputs(
    att, lab, quiz1, quiz2, exam
):
    with pytest.raises(ValueError):
        calc.total_score(att, lab, quiz1, quiz2, exam)


@pytest.mark.parametrize(
    "att, lab, quiz1, quiz2, exam",
    [
        (0, 40, 0, 0, 0),
        (10, 40, 10, 10, 30),
    ],
)
def test_total_score_lab_maximum(
    att, lab, quiz1, quiz2, exam
):
    result = calc.total_score(
        att, lab, quiz1, quiz2, exam
    )
    assert result <= 100


@pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab>50 шалгадаг, спец 0-40")
def test_total_score_lab_over_specification():
    # Лабораторийн онооны дээд хэмжээ 40 байх ёстой.
    with pytest.raises(ValueError):
        calc.total_score(0, 41, 0, 0, 0)


def test_total_score_never_exceeds_100():
    # Нийт оноо хэзээ ч 100-аас хэтрэх ёсгүй.
    result = calc.total_score(10, 40, 10, 10, 30)
    assert result == 100
    assert result <= 100


# ==========================================
# Нэмэлт интеграцийн тестүүд
# ==========================================

def test_letter_grade_and_gpa_integration():
    scores = [95, 85, 75, 65, 55]

    grades = [
        calc.letter_grade(score)
        for score in scores
    ]

    assert grades == ["A", "B", "C", "D", "F"]
    assert calc.gpa(scores) == pytest.approx(2.0)


def test_gpa_to_scholarship_integration():
    scores = [95, 95, 95, 95]
    student_gpa = calc.gpa(scores)

    scholarship = calc.scholarship(
        student_gpa, 15, False
    )

    assert student_gpa == 4.0
    assert scholarship == 100


# ==========================================
# Mutation testing: lab boundary mutants
# ==========================================

# ХАССАН (hallucination): ChatGPT `test_lab_score_50_is_accepted` (lab=49, 50 -> зөвшөөрөгдөнө)
# гэж бичсэн. Энэ нь спецификацийн "лаб 0-40"-тэй зөрчилдөж, НУУЦ АЛДААГ зөв зан төлөв болгон
# түгжих байсан, мөн доорх test_lab_score_50_boundary_rejects_mutant-тай шууд зөрчилддөг.


def test_lab_score_51_is_rejected():
    # lab > 51 мутантыг илрүүлнэ.
    # 51 оноог ValueError үүсгэнэ.
    with pytest.raises(ValueError):
        calc.total_score(0, 51, 0, 0, 0)


@pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py lab>50 шалгадаг, спец 0-40")
def test_lab_score_50_boundary_rejects_mutant():
    # lab > 49 мутантыг илрүүлнэ.
    # Спецификацийн дагуу 50 нь зөвшөөрөгдөхгүй.
    with pytest.raises(ValueError):
        calc.total_score(0, 50, 0, 0, 0)
