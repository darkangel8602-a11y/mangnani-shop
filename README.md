# 망나니의 샵장 — 정적 사이트

매일 추천템을 번호(NO.01, NO.02 …)로 모아 쿠팡 파트너스 링크로 연결하는 GitHub Pages용 정적 페이지입니다.

- 라이브: https://darkangel8602-a11y.github.io/mangnani-shop/
- 구조
  - `index.html` — 완성된 정적 페이지 (검색·카테고리 필터·sticky 바·배지·푸터 포함, JS 없이도 카드 전부 표시됨)
  - `items.json` — 상품 데이터 원본 (9개 항목, 카테고리, 배지 색상 테마)
  - `template.html` — HTML/CSS 템플릿 (`{{TITLE}}`, `{{CARDS}}` 등 자리표시자)
  - `build.py` — `items.json` + `template.html` → `index.html` 생성기 (검증 포함)
  - `assets/` — 실제 상품 이미지 9장 (상대경로 `./assets/...`)

## 매일 06:30 루틴에서 새 상품(NO.10, NO.11 …) 추가하는 법

1. 새 상품 이미지를 `assets/`에 저장합니다. (예: `assets/no10_xxx.jpg`)
2. `items.json`의 `"items"` 배열 맨 앞에 새 항목을 추가합니다.

```json
{
  "no": 10,
  "name": "상품명 (쿠팡 상품명 그대로)",
  "category": "life",
  "published": "2026-12-27",
  "badge": { "text": "★ 오늘의 추천", "theme": "rose" },
  "description": "한 줄 설명!",
  "url": "https://link.coupang.com/a/단축링크",
  "image": "./assets/no10_xxx.jpg",
  "imageAlt": "이미지 대체텍스트",
  "search": "상품명 키워드 카테고리 한글명"
}
```

- `category`: `life`(생활·겨울) / `tech`(가전·디지털) / `kitchen`(주방) / `beauty`(뷰티) 중 하나
- `badge.theme`: `rose`, `pink`, `violet`, `sky`, `amber`, `mint`, `green`, `indigo` (새 색이 필요하면 `badgeThemes`에 `{"color":"#…","bg":"#…"}` 추가 — 배지 색은 데이터에서 인라인으로 적용되어 CSS 수정 불필요)
- `published`: `YYYY-MM-DD` → 카드에는 `12/27 게시`로 자동 표시
- 번호(`NO.10`)와 정렬(내림차순)은 `no` 값에서 자동 계산됩니다.

3. 빌드:

```bash
cd work/mangnani-site && python3 build.py
```

`build.py`가 자동으로 막아 주는 것: 필수 필드 누락, `no` 중복, 없는 카테고리/테마, 이미지 파일 누락, 쿠팡 파트너스 링크가 아닌 URL, **문구 안의 가격·할인율 숫자(`…원`, `…%`)**.

4. 커밋·푸시하면 GitHub Pages에 1~2분 안에 반영됩니다.

```bash
git add . && git commit -m "add: NO.10 상품명" && git push
```

## 배포 정보

- 저장소: `darkangel8602-a11y/mangnani-shop` (public)
- GitHub Pages: `main` 브랜치 `/` 루트
- OG 이미지는 첫 번째 상품 이미지를 자동 사용합니다.
