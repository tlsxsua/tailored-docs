-- 기업별 최신 단계만 남기고, 취소·이탈 기업은 실적에서 제외한다.
WITH latest AS (
    SELECT company, stage, status,
           ROW_NUMBER() OVER (PARTITION BY company ORDER BY updated_at DESC) AS rn
    FROM progress
)
SELECT stage, COUNT(*) AS companies
FROM latest
WHERE rn = 1
  AND status = 'active'          -- 처음 버전은 이 조건이 없어 취소 기업까지 셌다
GROUP BY stage
ORDER BY stage;
