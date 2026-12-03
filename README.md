# tailored-docs

공고마다 이력서와 자기소개서를 손으로 고치던 일을 줄이려고 만든 도구입니다.
경력 데이터는 한 번만 정리해 두고, 공고별로 무엇을 앞에 둘지만 바꿔 PDF를 만듭니다.
Claude와 대화하며 코드를 짜고, 직접 실행해 결과를 확인하면서 고쳤습니다.

> 저장소의 인물·회사·수치는 모두 예시 데이터입니다.

## 왜 만들었나

취업 준비를 하며 공고마다 이력서를 고치다 보니 같은 작업이 계속 반복됐습니다.
공고가 원하는 키워드를 빠뜨리거나, 회사 이름을 잘못 남겨 두는 실수도 생겼습니다.
그래서 내용은 데이터로, 공고별 차이는 설정으로 분리했습니다.

## 구성

```
data/profile.json     경력·사례 원본 (한 번만 작성)
data/postings.json    공고별 설정: 강조 순서, 대표 사례, 자소서 문단, 확인할 키워드
build.py              HTML 생성 → Chrome headless로 PDF 변환
check_style.py        제출 전 문체 점검 (과장어, 요약형 마무리, 긴 문장 등)
kpi_check/            SQL 집계와 수기 집계 대조 예시
```

## 실행

```bash
python build.py ax_ops      # 공고 하나
python build.py --all       # 전체
```

실행하면 PDF와 함께 두 가지 점검 결과가 나옵니다.

```
[ax_ops]
  키워드 4/5 반영 (빠짐: 데이터 정합성)
완료: out/resume_ax_ops.pdf, out/cover_letter_ax_ops.pdf
```

## kpi_check: 자동 집계를 그대로 믿지 않기

인턴 업무에서 매주 기업별 진행 단계를 집계하는 일을 AI 에이전트로 자동화한 적이 있습니다.
몇 주 동안 수기 표와 나란히 비교해 보니 숫자가 달랐고, 원인은 중간에 취소하거나 이탈한 기업까지 실적으로 세고 있던 것이었습니다.
이 폴더는 그 문제를 예시 데이터로 재현한 것입니다.

```bash
cd kpi_check && python kpi_check.py
```

```
단계                      첫 버전    수정 후
center_approved            2       1
final_approved             1       1
roadmap_submitted          2       1

실적에서 제외된 기업: B테크(cancelled), D물산(dropped)
```

`kpi.sql`은 기업별 최신 상태만 남긴 뒤(`ROW_NUMBER`) 활성 기업만 세도록 고친 버전입니다.

## 필요 환경

- Python 3.9 이상 (외부 패키지 없음)
- Chrome 또는 Chromium (PDF 변환)
