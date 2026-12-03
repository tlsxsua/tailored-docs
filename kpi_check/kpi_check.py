"""주간 KPI 집계 + 수기 집계와의 대조

python kpi_check.py

1) CSV를 SQLite에 올려 kpi.sql로 단계별 기업 수를 집계한다.
2) 취소·이탈 필터가 없던 첫 버전 집계와 비교해 차이가 나는 기업을 보여 준다.
실제 업무에서 쓰던 데이터가 아니라, 당시 겪은 문제를 재현한 예시 데이터다.
"""
import csv
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent


def load(conn):
    conn.execute("CREATE TABLE progress (company TEXT, stage TEXT, status TEXT, updated_at TEXT)")
    with open(HERE / "sample_progress.csv", encoding="utf-8") as f:
        rows = [(r["company"], r["stage"], r["status"], r["updated_at"]) for r in csv.DictReader(f)]
    conn.executemany("INSERT INTO progress VALUES (?,?,?,?)", rows)


def main():
    conn = sqlite3.connect(":memory:")
    load(conn)
    fixed = dict(conn.execute((HERE / "kpi.sql").read_text(encoding="utf-8")).fetchall())
    naive_sql = (HERE / "kpi.sql").read_text(encoding="utf-8").replace("AND status = 'active'", "")
    naive = dict(conn.execute(naive_sql).fetchall())

    print(f"{'단계':<20}{'첫 버전':>8}{'수정 후':>8}")
    for stage in sorted(set(fixed) | set(naive)):
        print(f"{stage:<20}{naive.get(stage, 0):>8}{fixed.get(stage, 0):>8}")

    excluded = conn.execute("""
        SELECT company, status FROM progress p
        WHERE updated_at = (SELECT MAX(updated_at) FROM progress q WHERE q.company = p.company)
          AND status != 'active'
    """).fetchall()
    print("\n실적에서 제외된 기업:", ", ".join(f"{c}({s})" for c, s in excluded))


if __name__ == "__main__":
    main()
