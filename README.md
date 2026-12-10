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

---

## Хэсэг B: Hypothesis — шинж чанарт суурилсан тест

Файл: [`tests_hypothesis/test_properties.py`](tests_hypothesis/test_properties.py) — **17 шинж чанар, 5 төрөл** (гаралтын олонлог, муж/инвариант, алдааны гэрээ, метаморф, монотон).

| # | Шинж чанар | Функц | Төрөл |
|---|---|---|---|
| 1 | Үсгэн дүн `{A,B,C,D,F}` олонлогт | letter_grade | гаралтын олонлог |
| 2 | Өндөр оноо муу дүн авахгүй | letter_grade | монотон |
| 3 | 0..100-аас гадуур → ValueError | letter_grade | алдааны гэрээ |
| 4 | Голч 0..4 хооронд | gpa | муж/инвариант |
| 5 | Дарааллыг солиход голч өөрчлөгдөхгүй | gpa | метаморф |
| 6 | Жагсаалтыг давхарлахад голч хэвээр | gpa | метаморф |
| 7 | Хоосон жагсаалт → ValueError | gpa | алдааны гэрээ |
| 8 | Тэтгэлэг `{0,50,70,100}` олонлогт | scholarship | гаралтын олонлог |
| 9 | Зөрчилтэй бол үргэлж 0 | scholarship | муж/инвариант |
| 10–11 | gpa, credits өсөхөд тэтгэлэг буурахгүй | scholarship | монотон |
| 12 | gpa 0..4-өөс гадуур → ValueError | scholarship | алдааны гэрээ |
| 13 | **Спец-ын гэрээ:** мужид бол 0..100, гадуур бол ValueError | total_score | алдааны гэрээ + муж |
| 14 | Үр дүн ҮРГЭЛЖ 0..100 | total_score | муж/инвариант |
| 15 | Талбар бүрийн заагийг тусад нь (5 parametrize) | total_score | алдааны гэрээ |
| 16 | Сорил 1, 2-ыг солиход ижил | total_score | метаморф |
| 17 | Ирц +1 бол нийт оноо өснө | total_score | монотон |

`total_score`-ийн оролтыг спецификацаас **өргөн** `st.integers(-5, 60)` мужаас үүсгэсэн.

```bash
pytest tests_hypothesis --cov=calc --cov-branch     # 2 failed, 19 passed
```

| Хэмжүүр | Үр дүн |
|---|---|
| Line coverage | **100%** (39/39) |
| Branch coverage | **100%** (30/30) |

### Нуугдсан алдаа олдсон — сөрөг жишээ (shrinking-ийн дараа)

```
E           Failed: DID NOT RAISE <class 'ValueError'>
E           Failing test case: test_total_score_contract(
E               att=0,
E               lab=41,
E               q1=0,
E               q2=0,
E               exam=0,
E           )
...
E           Failing test case: test_total_score_single_field_bound(
E               field='lab',
E               value=41,
E           )
FAILED tests_hypothesis/test_properties.py::test_total_score_contract
FAILED tests_hypothesis/test_properties.py::test_total_score_single_field_bound[lab]
```

**Тайлбар:** спецификаци лабын оноог **0–40** гэсэн ч код `if lab < 0 or lab > 50` гэж шалгадаг
(`calc.py:62`, алдааны мессеж нь хүртэл "0-40" гэсэн). Иймд `lab` = 41..50 утга ValueError өгөхгүйгээр
хүлээн авагдаж, нийт оноо **110** хүртэл гарч "ҮРГЭЛЖ 0-100" гэсэн инвариантыг ч зөрчинө
(`total_score(10, 50, 10, 10, 30) == 110`). Hypothesis санамсаргүй олсон том жишээг
хамгийн жижиг `lab=41`, бусад нь 0 болтол shrink хийсэн — алдааны яг заагийг зааж байна.
Засвар: `lab > 50` → `lab > 40`. (Даалгаврын дагуу кодыг засаагүй, унасан тестүүд нь олдворын баримт.)

### Туршилт: муж ба жишээний тоо олдоцод хэрхэн нөлөөлөх вэ

| Үүсгэлтийн тохиргоо | Алдаа олдсон seed |
|---|---|
| 5 талбар бүгд `-5..60`, `max_examples=100` (анхдагч) | **5 / 40** |
| 5 талбар бүгд `-5..60`, `max_examples=1000` | **9 / 10** |
| Талбар бүрийг тусад нь `-5..60` (#15), 100 жишээ | үргэлж |
| Спецификацийн муж `lab ∈ 0..40`, `max_examples=5000` | **0 / 10** — хэзээ ч олдохгүй |

- Спецификацийн мужид л үүсгэвэл `lab > 40` утга огт гарахгүй тул хэчнээн олон жишээ ажиллуулсан ч
  алдаа илрэхгүй — **үүсгэгчийн муж нь oracle-оос чухал**.
- 5 хэмжээст өргөн мужид "lab нь 41..50, бусад 4 нь хүчинтэй" байх магадлал жигд тархалтаар ~0.03% тул (Hypothesis зааг утга руу хазайдаг ч) анхдагч 100 жишээнд
  ихэвчлэн таардаггүй. Иймд #13, #14-т `@settings(max_examples=1000)` тавьж, #15-аар талбар бүрийг тусгаарласан.
- #14 ("үргэлж 0..100") нь 1000 жишээнд ч ихэвчлэн нэвтэрдэг: нийлбэр 100-аас давахын тулд `lab>40` дээр бусад
  талбар бараг дээд утгадаа байх ёстой — ховор. Нэг алдааг олох хэд хэдэн шинж чанартай байх нь найдвартай.
