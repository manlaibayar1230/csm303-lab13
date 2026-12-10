"""mutmut 3.x-ийг багц бүрээр ажиллуулж, гаралтыг results/mutmut-<багц>.txt-д хадгална.

mutmut 3.x-д --paths-to-mutate туг байхгүй тул pyproject.toml-ын [tool.mutmut] хэсгийг
багц бүрд дахин бичнэ (pytest_add_cli_args_test_selection, also_copy).

Хэрэглээ:  python tools/run_mutmut.py [tests_pynguin tests_hypothesis ...]
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MUTMUT = Path(sys.executable).with_name("mutmut.exe" if os.name == "nt" else "mutmut")

# Багц бүр эх код дээр НОГООН байх ёстой (xfail зөвшөөрнө). Hypothesis-ийн 2 тест нуугдсан
# алдааг барьж унадаг тул mutmut-ийн үед л --deselect хийнэ (README-д тайлбартай).
EXTRA = {
    "tests_hypothesis": [
        "--hypothesis-seed=0",
        "--deselect", "tests_hypothesis/test_properties.py::test_total_score_contract",
        "--deselect", "tests_hypothesis/test_properties.py::test_total_score_single_field_bound[lab]",
    ],
}

SUITES = ["tests_pynguin", "tests_hypothesis", "tests_ai1", "tests_ai2", "tests_ai3_haiku"]


def write_config(suite):
    args = [f"{suite}/"] + EXTRA.get(suite, [])
    toml_list = ", ".join(f'"{a}"' for a in args)
    (ROOT / "pyproject.toml").write_text(
        "[tool.mutmut]\n"
        'source_paths = ["calc.py"]\n'
        f'also_copy = ["{suite}/"]\n'
        f"pytest_add_cli_args_test_selection = [{toml_list}]\n",
        encoding="utf-8")


def run(cmd):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout + p.stderr


def main(suites):
    (ROOT / "results").mkdir(exist_ok=True)
    for suite in suites:
        write_config(suite)
        for attempt in range(3):  # «failed to collect stats» гарвал дахин
            shutil.rmtree(ROOT / "mutants", ignore_errors=True)
            code, out = run([str(MUTMUT), "run"])
            if code == 0 and "failed to collect stats" not in out.lower():
                break
            print(f"  {suite}: дахин оролдож байна ({attempt + 1})", flush=True)
        else:
            print(f"!! {suite}: mutmut амжилтгүй\n{out[-2000:]}")
            continue
        # Сүүлийн progress мөрөөс тоо гаргах: "107/107  🎉 82 🫥 0  ⏰ 0  🤔 0  🙁 25  🔇 0  🧙 0"
        last = re.findall(r"(\d+)/(\d+)\s+🎉 (\d+) 🫥 (\d+)\s+⏰ (\d+)\s+🤔 (\d+)\s+🙁 (\d+)\s+🔇 (\d+)", out)[-1]
        done, total, killed, no_tests, timeout, suspicious, survived, skipped = map(int, last)
        score = 100 * (killed + timeout) / total
        _, results = run([str(MUTMUT), "results"])
        surv = [l.strip() for l in results.splitlines() if l.strip().endswith(": survived")]
        header = (f"# mutmut {suite}\n"
                  f"# pytest args: {[suite + '/'] + EXTRA.get(suite, [])}\n"
                  f"# total={total} killed={killed} timeout={timeout} survived={survived} "
                  f"no_tests={no_tests} suspicious={suspicious} skipped={skipped}\n"
                  f"# mutation score = (killed+timeout)/total = {score:.1f}%\n\n")
        (ROOT / "results" / f"mutmut-{suite}.txt").write_text(header + results, encoding="utf-8")
        print(f"{suite:18s} {killed + timeout}/{total} = {score:.1f}%  (survived {len(surv)})", flush=True)
    write_config("tests_ai1")  # анхдагч тохиргоо


if __name__ == "__main__":
    main(sys.argv[1:] or SUITES)
