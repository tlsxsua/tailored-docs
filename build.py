"""공고별 맞춤 이력서·자기소개서 PDF 생성기

사용법:
    python build.py <posting_key>          # 예: python build.py ax_ops
    python build.py --all                  # postings.json의 모든 공고

같은 경력 데이터(profile.json)에서 공고(postings.json)마다
강조할 항목의 순서, 대표 사례, 소개 문구를 바꿔 PDF로 만든다.
PDF 변환은 Chrome headless의 print-to-pdf를 쓴다.
"""
import html
import json
import shutil
import subprocess
import sys
from pathlib import Path

from check_style import check

ROOT = Path(__file__).parent
OUT = ROOT / "out"
CSS = (ROOT / "templates" / "style.css").read_text(encoding="utf-8")


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def find_chrome() -> str:
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        path = shutil.which(name)
        if path:
            return path
    raise SystemExit("Chrome/Chromium이 필요합니다.")


def to_pdf(html_text: str, pdf_path: Path) -> None:
    html_path = pdf_path.with_suffix(".html")
    html_path.write_text(html_text, encoding="utf-8")
    subprocess.run(
        [find_chrome(), "--headless", "--no-sandbox", "--disable-gpu",
         "--no-pdf-header-footer", f"--print-to-pdf={pdf_path}", str(html_path)],
        check=True, capture_output=True,
    )


def case_html(case: dict) -> str:
    rows = "".join(f"<tr><td class='k'>{esc(k)}</td><td>{esc(v)}</td></tr>" for k, v in case["rows"])
    return f"<div class='case'><div class='t'>{esc(case['title'])}</div><table>{rows}</table></div>"


def resume_html(p: dict, post: dict) -> str:
    exp = p["experience"][0]
    bullets = "".join(f"<li>{esc(exp['bullets'][k])}</li>" for k in post["bullet_order"])
    cases = "".join(case_html(p["cases"][k]) for k in post["cases"])
    edu = "".join(f"<tr><td class='d'>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in p["education"])
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<h1>{esc(p['name'])} <span class="en">{esc(p['name_en'])}</span></h1>
<div class="meta">{esc(p['contact'])}</div>
<div class="apply">지원: {esc(post['company'])} {esc(post['role'])}</div>
<div class="tag">{esc(post['tagline'])}</div>
<h2>대표 경험</h2>{cases}
<h2>경력</h2><div class="job">{esc(exp['org'])} <span>| {esc(exp['period'])}</span></div>
<div class="sub">{esc(exp['summary'])}</div><ul>{bullets}</ul>
<h2>학력</h2><table>{edu}</table>
<h2>자격 · 스킬</h2><ul><li>{esc(p['certs'])}</li><li>{esc(p['skills'])}</li></ul>
</body></html>"""


def cover_html(p: dict, post: dict) -> str:
    secs = "".join(f"<h2>{esc(t)}</h2><p>{esc(b)}</p>" for t, b in post["cover_letter"])
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<h1>자기소개서 <span class="en">{esc(p['name'])}</span></h1>
<div class="apply">{esc(post['company'])} {esc(post['role'])} 지원</div>{secs}</body></html>"""


def keyword_coverage(text: str, keywords: list) -> str:
    hit = [k for k in keywords if k.lower() in text.lower()]
    miss = [k for k in keywords if k not in hit]
    return f"키워드 {len(hit)}/{len(keywords)} 반영" + (f" (빠짐: {', '.join(miss)})" if miss else "")


def build(key: str, profile: dict, postings: dict) -> None:
    post = postings[key]
    OUT.mkdir(exist_ok=True)
    r_html, c_html = resume_html(profile, post), cover_html(profile, post)

    # 제출 전 점검: 문체 체크 + 공고 키워드 반영률
    cover_text = " ".join(b for _, b in post["cover_letter"])
    for issue in check(cover_text):
        print(f"  [문체] {issue}")
    print(f"  {keyword_coverage(r_html + cover_text, post['keywords'])}")

    to_pdf(r_html, OUT / f"resume_{key}.pdf")
    to_pdf(c_html, OUT / f"cover_letter_{key}.pdf")
    print(f"완료: out/resume_{key}.pdf, out/cover_letter_{key}.pdf")


def main() -> None:
    profile = json.loads((ROOT / "data" / "profile.json").read_text(encoding="utf-8"))
    postings = json.loads((ROOT / "data" / "postings.json").read_text(encoding="utf-8"))
    keys = list(postings) if sys.argv[1:] == ["--all"] else sys.argv[1:]
    if not keys:
        raise SystemExit(__doc__)
    for k in keys:
        print(f"[{k}]")
        build(k, profile, postings)


if __name__ == "__main__":
    main()
