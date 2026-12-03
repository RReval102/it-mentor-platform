"""JUnit XML -> Markdown-таблица для страницы запуска в GitHub Actions.

Один и тот же скрипт лежит в обоих репозиториях (it-mentor-platform и
it-mentor-platform2), чтобы сводки API-тестов выглядели одинаково.

    python ci/junit_summary.py <путь-к-junit.xml> "<заголовок>" >> "$GITHUB_STEP_SUMMARY"
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

STATUS = {"passed": "✅", "failed": "❌", "skipped": "⏭️"}


def read_cases(path):
    for case in ET.parse(path).iter("testcase"):
        if case.find("failure") is not None or case.find("error") is not None:
            status = "failed"
        elif case.find("skipped") is not None:
            status = "skipped"
        else:
            status = "passed"
        name = case.get("name", "")
        match = re.search(r"api[-_](\d+)", name, re.IGNORECASE)
        scenario = f"API-{match.group(1)}" if match else "—"
        yield scenario, name, status, float(case.get("time") or 0)


def main():
    path, title = Path(sys.argv[1]), sys.argv[2]
    print(f"## {title}\n")
    if not path.exists():
        print(f"❌ Файл с результатами не найден: `{path}` — тесты не запустились.\n")
        return
    cases = sorted(read_cases(path))
    counts = {s: sum(1 for c in cases if c[2] == s) for s in STATUS}
    total_time = sum(c[3] for c in cases)
    print(
        f"**{counts['passed']} из {len(cases)} прошло**"
        f" · упало: {counts['failed']} · пропущено: {counts['skipped']}"
        f" · время: {total_time:.2f} с\n"
    )
    print("| Сценарий | Тест | Результат | Время, с |")
    print("|---|---|---|---|")
    for scenario, name, status, seconds in cases:
        print(f"| {scenario} | `{name}` | {STATUS[status]} | {seconds:.3f} |")
    print()


if __name__ == "__main__":
    main()
