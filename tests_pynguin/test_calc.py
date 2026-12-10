#  This file was automatically generated using Pynguin.

import pytest
import sys
import calc

calc_ = sys.modules["calc"]


def test_0():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"9\xd7f\x05%,\xac\x8b$\xd2\x18\x16S\xf9\xe7\rc\xf6\x01")


def test_1():
    var_2 = False
    var_115 = calc_.scholarship(gpa_val=4, credits=True, has_violation=var_2)
    assert var_115 == 50
    var_116 = calc_.scholarship(gpa_val=3.4, credits=var_115, has_violation=var_2)
    assert var_116 == 70


def test_2():
    var_2 = False
    var_34 = calc_.scholarship(gpa_val=4, credits=True, has_violation=var_2)
    assert var_34 == 50
    with pytest.raises(ValueError):
        calc_.gpa(scores=False)


def test_3():
    var_2 = True
    var_7 = calc_.scholarship(gpa_val=var_2, credits=var_2, has_violation=str)
    assert var_7 == 0


def test_4():
    var_2 = False
    var_50 = calc_.total_score(
        att=var_2, lab=var_2, quiz1=True, quiz2=var_2, exam=var_2
    )
    assert var_50 == 1


def test_5():
    var_2 = False
    var_85 = calc_.scholarship(gpa_val=4, credits=True, has_violation=var_2)
    assert var_85 == 50
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_85, lab=complex(-2056.5, -454.77), quiz1=var_2, quiz2=True, exam=()
        )


@pytest.mark.xfail(strict=True)
def test_6():
    var_15 = calc_.gpa(scores=[False, True])
    assert var_15 == pytest.approx(0.0, abs=0.01, rel=0.01)
    calc_.gpa(scores={"B": -3362.05, "C": True})


def test_7():
    var_0 = calc_.letter_grade
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=-3446, credits=None, has_violation=var_0)


def test_8():
    with pytest.raises(ValueError):
        calc_.gpa(scores={3.8, -1839.35, 517})


def test_9():
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=52, credits=set(), has_violation=[70])


def test_10():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"H\x17fE\xd8\x91")


def test_11():
    var_2 = False
    var_34 = calc_.scholarship(gpa_val=4, credits=True, has_violation=var_2)
    assert var_34 == 50


def test_12():
    var_2 = False
    var_59 = calc_.total_score(
        att=var_2, lab=var_2, quiz1=True, quiz2=var_2, exam=var_2
    )
    assert var_59 == 1
    var_60 = calc_.scholarship(gpa_val=var_59, credits=var_2, has_violation=set())
    assert var_60 == 0


def test_13():
    var_2 = False
    var_7 = calc_.scholarship(gpa_val=var_2, credits=var_2, has_violation=var_2)
    assert var_7 == 0
    var_33 = calc_.letter_grade
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=var_7, credits=-1832.26, has_violation=var_33)


def test_14():
    var_2 = True
    with pytest.raises(ValueError):
        calc_.total_score(
            att=-573.87, lab=var_2, quiz1=var_2, quiz2=2798.63, exam=b"\x88\xa2\xf5\xa0"
        )


def test_15():
    var_2 = False
    with pytest.raises(ValueError):
        calc_.total_score(att=var_2, lab=var_2, quiz1=-428, quiz2=-1839.35, exam=var_2)


def test_16():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"2d\x07\x9cE\x1e\xd0\x91\xe4\x9a\xecm")


def test_17():
    var_64 = bool
    with pytest.raises(ValueError):
        calc_.total_score(
            att=False,
            lab=1629,
            quiz1=var_64,
            quiz2=b'W\x95;\xef\x9d\x801\xca\xa9"\x0b?',
            exam=var_64,
        )


def test_18():
    var_2 = False
    var_36 = calc_.scholarship(gpa_val=4, credits=True, has_violation=var_2)
    assert var_36 == 50
    with pytest.raises(ValueError):
        calc_.total_score(att=var_2, lab=var_2, quiz1=var_36, quiz2=var_36, exam=[])


def test_19():
    var_2 = True
    with pytest.raises(ValueError):
        calc_.total_score(att=var_2, lab=var_2, quiz1=var_2, quiz2=var_2, exam=-1981)


def test_20():
    with pytest.raises(ValueError):
        calc_.total_score(
            att=False,
            lab=-222,
            quiz1=[778.92, 14.29],
            quiz2=bool,
            exam=lambda *args, **kwargs: [True],
        )


def test_21():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b">\x93\xc2\xe4\x93\x1ea")


def test_22():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"U\xd5?)\x8f\xbc\xfdL\x90\x05\xc8\xd7\x87\x07v\x8c\x06\n")


def test_23():
    var_2 = False
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_2, lab=var_2, quiz1=0, quiz2=-222, exam=lambda *args, **kwargs: []
        )


def test_24():
    var_2 = True
    with pytest.raises(ValueError):
        calc_.total_score(att=var_2, lab=var_2, quiz1=var_2, quiz2=2213, exam=(var_2,))


def test_25():
    var_2 = True
    var_71 = calc_.scholarship(gpa_val=4, credits=True, has_violation=var_2)
    assert var_71 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=var_2, lab=var_71, quiz1=var_2, quiz2=var_2, exam=3468.23)
