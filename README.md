# Лаб 13 — Автомат тест үүсгэх гурван аргын уралдаан

Бай модуль: [`calc.py`](calc.py) — `letter_grade`, `gpa`, `scholarship`, `total_score`.
Спецификаци (oracle) нь модулийн толгойн docstring-д.

**Орчин:** Windows 11, Python 3.12.10, venv. pytest 8.4.2, pytest-cov 7.1.0, Pynguin 0.48.0,
Hypothesis 6.170.36, mutmut 3.10.0.

```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -c "import calc; print(calc.letter_grade(95))"   # A
```

---

## Хэсэг A: Pynguin — хайлтад суурилсан үүсгэлт

```bash
export PYNGUIN_DANGER_AWARE=1
pynguin --project-path . --module-name calc --output-path tests_pynguin --maximum-search-time 120
pytest tests_pynguin -q                                   # 25 passed, 1 xfailed
pytest tests_pynguin --cov=calc --cov-report=term --cov-branch
```

| Хэмжүүр | Үр дүн |
|---|---|
| Үүссэн тест | 26 (25 passed, 1 xfail) |
| Line coverage | **97.4%** (38/39 мөр) |
| Branch coverage | **96.7%** (29/30 салаа) |
| Хамраагүй | `calc.py:51` — `scholarship`-ийн `return 100` (gpa≥3.8 **ба** credits≥15) |

### Үүссэн тестийн ажиглалт

```python
def test_1():
    var_2 = False
    var_115 = calc_.scholarship(gpa_val=4, credits=True, has_violation=var_2)
    assert var_115 == 50
    var_116 = calc_.scholarship(gpa_val=3.4, credits=var_115, has_violation=var_2)
    assert var_116 == 70
```

```python
def test_4():
    var_2 = False
    var_50 = calc_.total_score(att=var_2, lab=var_2, quiz1=True, quiz2=var_2, exam=var_2)
    assert var_50 == 1
```

```python
def test_17():
    var_64 = bool
    with pytest.raises(ValueError):
        calc_.total_score(att=False, lab=1629, quiz1=var_64,
                          quiz2=b'W\x95;\xef\x9d\x801\xca\xa9"\x0b?', exam=var_64)
```

- **Assertion нь regression маягийн.** `assert var_115 == 50` гэдэг нь "спецификаци 50 гэж хэлдэг" биш,
  "код одоо 50 буцааж байна" гэдгийг л тэмдэглэсэн. Pynguin кодоо ажиллуулаад гарсан утгыг assert болгодог.
- **Утгагүй төрлийн оролт.** `credits=True`, `att=False`, `gpa(scores=b"...")`, `exam=lambda ...`,
  `complex(-2056.5, -454.77)` — Python-ы `bool` нь `int`-ийн дэд төрөл тул `True` = 1 гэж
  тооцогдоно. Хүн ингэж бичихгүй; хүний тест "4.0 голчтой, 15 кредиттэй оюутан" гэх мэт домэйны утга хэрэглэнэ.
- **Нэр, санаа байхгүй.** `test_0..test_25`, `var_115` — тест юуг шалгаж буйг нэрнээс нь мэдэхгүй.
  `test_17` шиг тестүүд эхний нөхцөл (`lab=1629`) дээр унах тул бусад аргументын хачин утгууд огт хамаагүй.
- **xfail тест.** `test_6` нь `gpa(scores={"B": ..., "C": True})` дуудахад `TypeError` гарсныг
  `@pytest.mark.xfail(strict=True)`-ээр тэмдэглэсэн — Pynguin "энэ буруу" гэж шүүхгүй, "ингэж ажилладаг" гэж бичсэн.
- Хүний тест зааг утга (89.99/90, credits 14/15), нэртэй parametrize, спецификацаас гаргасан хүлээгдэх утгатай байдаг.

### Pynguin нуугдсан алдааг олсон уу? — **Үгүй.**

Pynguin-ийн бүх assertion одоогийн зан төлөвийг тэмдэглэдэг тул спецификаци мэдэхгүй; хэрэв `lab=45`
гэх мэт оролт үүсгэсэн байсан ч `assert ... == 45+...` гэж *буруу үр дүнг зөв* гэж бичих байсан.
Хамралт 97% хэдий ч `lab > 50` нөхцөлийн "41..50" муж ямар ч салаа шинээр нээдэггүй тул хайлтын
fitness үүнийг онцгойлохгүй. Иймд regression oracle-тай арга спецификацийн алдааг олох чадваргүй.

Windows дээр ажиллуулахад `Experienced timeout from test-case execution` гэх анхааруулга олон гарсан
(subprocess-ийн удаашрал), гэхдээ үр дүнд нөлөөлөөгүй.
