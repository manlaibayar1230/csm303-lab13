"""Hypothesis шинж чанарууд — calc.py-гийн docstring спецификацаас гаргасан.

Төрлүүд (Лекц 13 каталог):
  [OUT]  гаралтын олонлог          [RANGE] муж / инвариант
  [ERR]  алдааны гэрээ              [META]  метаморф
  [MONO] монотон                    [ORACLE] загвар / тест oracle
"""
import pytest
from hypothesis import example, given, settings, strategies as st

import calc

finite = dict(allow_nan=False, allow_infinity=False)
valid_score = st.floats(min_value=0, max_value=100, **finite)

# total_score-ийн хүчинтэй мужууд (СПЕЦИФИКАЦИ)
LIMITS = {"att": 10, "lab": 40, "quiz1": 10, "quiz2": 10, "exam": 30}


# ---------------------------------------------------------------- letter_grade
@given(score=valid_score)
def test_letter_grade_in_valid_set(score):  # [OUT]
    assert calc.letter_grade(score) in {"A", "B", "C", "D", "F"}


@given(a=valid_score, b=valid_score)
def test_letter_grade_monotone(a, b):  # [MONO] өндөр оноо муу дүн авахгүй
    lo, hi = sorted((a, b))
    order = "FDCBA"
    assert order.index(calc.letter_grade(lo)) <= order.index(calc.letter_grade(hi))


@given(score=st.one_of(st.floats(max_value=-1e-9, **finite),
                       st.floats(min_value=100.000001, **finite)))
def test_letter_grade_rejects_out_of_range(score):  # [ERR]
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# ------------------------------------------------------------------------- gpa
@given(scores=st.lists(valid_score, min_size=1, max_size=20))
def test_gpa_within_0_4(scores):  # [RANGE]
    assert 0 <= calc.gpa(scores) <= 4


@given(scores=st.lists(valid_score, min_size=1, max_size=20), data=st.data())
def test_gpa_permutation_invariant(scores, data):  # [META] дараалал солиход голч өөрчлөгдөхгүй
    shuffled = data.draw(st.permutations(scores))
    assert calc.gpa(shuffled) == pytest.approx(calc.gpa(scores))


@given(scores=st.lists(valid_score, min_size=1, max_size=10))
def test_gpa_duplicating_list_keeps_value(scores):  # [META] жагсаалтыг давхарлахад голч хэвээр
    assert calc.gpa(scores + scores) == pytest.approx(calc.gpa(scores))


def test_gpa_empty_raises():  # [ERR]
    with pytest.raises(ValueError):
        calc.gpa([])


# ----------------------------------------------------------------- scholarship
gpa_vals = st.floats(min_value=0, max_value=4, **finite)
credit_vals = st.integers(min_value=0, max_value=40)


@given(g=gpa_vals, c=credit_vals, v=st.booleans())
def test_scholarship_output_set(g, c, v):  # [OUT]
    assert calc.scholarship(g, c, v) in {0, 50, 70, 100}


@given(g=gpa_vals, c=credit_vals)
def test_scholarship_violation_always_zero(g, c):  # [RANGE] инвариант
    assert calc.scholarship(g, c, True) == 0


@given(g1=gpa_vals, g2=gpa_vals, c=credit_vals)
def test_scholarship_monotone_in_gpa(g1, g2, c):  # [MONO]
    lo, hi = sorted((g1, g2))
    assert calc.scholarship(lo, c, False) <= calc.scholarship(hi, c, False)


@given(g=gpa_vals, c1=credit_vals, c2=credit_vals)
def test_scholarship_monotone_in_credits(g, c1, c2):  # [MONO]
    lo, hi = sorted((c1, c2))
    assert calc.scholarship(g, lo, False) <= calc.scholarship(g, hi, False)


@given(g=st.one_of(st.floats(max_value=-1e-9, **finite), st.floats(min_value=4.000001, **finite)),
       c=credit_vals)
def test_scholarship_rejects_bad_gpa(g, c):  # [ERR]
    with pytest.raises(ValueError):
        calc.scholarship(g, c, False)


# ----------------------------------------------------------------- total_score
# ЧУХАЛ: мужийг спецификациас ӨРГӨН авч үүсгэнэ — заагийн гаднах утга орох ёстой.

# Hypothesis-ийн олсон (shrink хийсэн) сөрөг жишээг @example-ээр тогтоож, xfail(strict=True) болгов:
# санамсаргүй seed-ээс үл хамааран тест ҮРГЭЛЖ энэ жишээн дээр унана (xfailed), алдааг засвал
# XPASS болж strict-ээр улайна — засварыг сануулна.
BUG = pytest.mark.xfail(strict=True, reason="НУУЦ АЛДАА: calc.py:62 lab > 50 шалгадаг, спец 0-40")
wide = st.integers(min_value=-5, max_value=60)


def _in_spec(att, lab, q1, q2, exam):
    vals = dict(att=att, lab=lab, quiz1=q1, quiz2=q2, exam=exam)
    return all(0 <= vals[k] <= LIMITS[k] for k in LIMITS)


@BUG
@settings(max_examples=1000)  # 5 хэмжээст өргөн мужид 100 жишээ хангалтгүй (README-г үз)
@given(att=wide, lab=wide, q1=wide, q2=wide, exam=wide)
@example(att=0, lab=41, q1=0, q2=0, exam=0)  # Hypothesis-ийн shrink хийсэн сөрөг жишээ
def test_total_score_contract(att, lab, q1, q2, exam):  # [ERR] + [RANGE] спец-ын гэрээ
    if _in_spec(att, lab, q1, q2, exam):
        assert 0 <= calc.total_score(att, lab, q1, q2, exam) <= 100
    else:
        with pytest.raises(ValueError):
            calc.total_score(att, lab, q1, q2, exam)


@BUG
@settings(max_examples=1000)
@given(att=wide, lab=wide, q1=wide, q2=wide, exam=wide)
@example(att=10, lab=50, q1=10, q2=10, exam=30)  # 110 — санамсаргүй ~1% л олддог тул тогтоов (flaky байхаас сэргийлэх)
def test_total_score_always_0_100(att, lab, q1, q2, exam):  # [RANGE] "ҮРГЭЛЖ 0-100"
    try:
        result = calc.total_score(att, lab, q1, q2, exam)
    except ValueError:
        return
    assert 0 <= result <= 100


@pytest.mark.parametrize(
    "field", [pytest.param(f, marks=BUG) if f == "lab" else f for f in LIMITS])
@given(value=st.integers(min_value=-5, max_value=60))
@example(value=41)  # Hypothesis-ийн shrink хийсэн сөрөг жишээ (field="lab")
def test_total_score_single_field_bound(field, value):  # [ERR] талбар бүрийн заагийг тусад нь
    args = dict.fromkeys(LIMITS, 0)
    args[field] = value
    if 0 <= value <= LIMITS[field]:
        assert calc.total_score(**args) == value
    else:
        with pytest.raises(ValueError):
            calc.total_score(**args)


@given(att=st.integers(0, 10), lab=st.integers(0, 40), q1=st.integers(0, 10),
       q2=st.integers(0, 10), exam=st.integers(0, 30))
def test_total_score_quiz_swap(att, lab, q1, q2, exam):  # [META] сорил 1, 2-ыг солиход ижил
    assert calc.total_score(att, lab, q1, q2, exam) == calc.total_score(att, lab, q2, q1, exam)


@given(att=st.integers(0, 9), lab=st.integers(0, 40), q1=st.integers(0, 10),
       q2=st.integers(0, 10), exam=st.integers(0, 30))
def test_total_score_monotone_in_attendance(att, lab, q1, q2, exam):  # [MONO]
    assert calc.total_score(att + 1, lab, q1, q2, exam) > calc.total_score(att, lab, q1, q2, exam)
