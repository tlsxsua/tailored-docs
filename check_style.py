"""자기소개서 문체 점검기

AI가 쓴 티가 나는 표현을 제출 전에 찾아낸다.
    python check_style.py "점검할 문장"
"""
import re
import sys

RULES = [
    (r"[—–]", "긴 대시(—)는 한국어 자소서에서 어색함"),
    (r"(결론적으로|요약하자면|종합하면)", "요약형 마무리 표현"),
    (r"(혁신적|획기적|탁월한|완벽한|최고의)", "근거 없는 과장 표현"),
    (r"[\U0001F300-\U0001FAFF]", "이모지 사용"),
    (r"\?\s*$", "질문으로 끝나는 문단"),
    (r"(\S+,\s*\S+,\s*그리고\s*\S+)", "세 가지 나열 패턴"),
]


def check(text: str) -> list:
    issues = []
    for pattern, msg in RULES:
        for m in re.finditer(pattern, text):
            issues.append(f"{msg}: '{m.group(0)}'")
    for sent in re.split(r"(?<=[.!?])\s+", text):
        if len(sent) > 120:
            issues.append(f"문장이 깁니다({len(sent)}자): '{sent[:30]}…'")
    return issues


if __name__ == "__main__":
    found = check(" ".join(sys.argv[1:]) or sys.stdin.read())
    print("\n".join(found) if found else "문제 없음")
