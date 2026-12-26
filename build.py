#!/usr/bin/env python3
"""「망나니의 샵장」 정적 페이지 빌더.

사용법:
    python3 build.py

- 입력: items.json (상품 데이터, 카테고리, 배지 테마)
- 템플릿: template.html
- 출력: index.html (GitHub Pages 정적 호스팅용)

매일 새 상품을 추가할 때는 items.json의 "items" 배열 맨 앞에
"no": 10 인 항목을 하나 추가한 뒤 build.py를 실행하면 된다.
(정렬은 no 내림차순으로 자동 처리된다.)
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ITEMS_PATH = ROOT / "items.json"
TEMPLATE_PATH = ROOT / "template.html"
OUT_PATH = ROOT / "index.html"

PRICE_RE = re.compile(r"\d[\d,]*\s*원")
PERCENT_RE = re.compile(r"\d+(?:\.\d+)?\s*%")
REQUIRED_FIELDS = (
    "no",
    "name",
    "category",
    "published",
    "badge",
    "description",
    "url",
    "image",
    "imageAlt",
    "search",
)


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def fail(message: str) -> "None":
    print(f"[build] 오류: {message}", file=sys.stderr)
    sys.exit(1)


def load_data() -> dict:
    try:
        data = json.loads(ITEMS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"items.json을 읽지 못했습니다: {exc}")
    if not isinstance(data.get("items"), list) or not data["items"]:
        fail("items.json에 items 배열이 비어 있습니다.")
    return data


def validate(data: dict) -> list[dict]:
    site = data.get("site", {})
    for key in ("name", "title", "description", "url"):
        if not site.get(key):
            fail(f"site.{key} 값이 없습니다.")

    categories = data.get("categories", [])
    cat_keys = {c["key"] for c in categories}
    if "all" not in cat_keys:
        fail("categories에 key 'all' 탭이 필요합니다.")
    themes = data.get("badgeThemes", {})

    seen_nos: set[int] = set()
    items = data["items"]
    for raw in items:
        for field in REQUIRED_FIELDS:
            if field not in raw or raw[field] in (None, ""):
                fail(f"상품 항목에 '{field}' 필드가 없습니다: {raw.get('no', raw.get('name', '?'))}")
        no = raw["no"]
        if not isinstance(no, int) or no < 1:
            fail(f"no는 1 이상의 정수여야 합니다: {no!r}")
        if no in seen_nos:
            fail(f"no {no}가 중복되었습니다.")
        seen_nos.add(no)
        if raw["category"] not in cat_keys or raw["category"] == "all":
            fail(f"NO.{no:02d}의 category '{raw['category']}'가 categories에 없습니다.")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(raw["published"])):
            fail(f"NO.{no:02d}의 published는 YYYY-MM-DD 형식이어야 합니다: {raw['published']!r}")
        badge = raw["badge"]
        if not isinstance(badge, dict) or not badge.get("text") or badge.get("theme") not in themes:
            fail(f"NO.{no:02d}의 badge.text/badge.theme을 확인하세요.")
        url_str = str(raw["url"])
        is_short = url_str.startswith("https://link.coupang.com/a/")
        is_affsdp = (
            url_str.startswith("https://link.coupang.com/re/AFFSDP?")
            and "lptag=AF8647147" in url_str
        )
        if not (is_short or is_affsdp):
            fail(f"NO.{no:02d}의 url이 쿠팡 파트너스 링크가 아닙니다: {raw['url']}")
        image_rel = str(raw["image"]).removeprefix("./")
        if not (ROOT / image_rel).is_file():
            fail(f"NO.{no:02d}의 이미지 파일이 없습니다: {image_rel}")
        # 가격·할인율 숫자 금지 (표시 문구 전체 검사)
        texts = [raw["name"], raw["description"], badge["text"], raw["search"], raw["imageAlt"]]
        for text in texts:
            if PRICE_RE.search(str(text)) or PERCENT_RE.search(str(text)):
                fail(f"NO.{no:02d} 문구에 가격/할인율 숫자가 들어 있습니다: {text!r}")

    return sorted(items, key=lambda it: it["no"], reverse=True)


def render_tabs(categories: list[dict]) -> str:
    lines = []
    for cat in categories:
        pressed = "true" if cat["key"] == "all" else "false"
        dot = (
            f'<span class="dot" style="background:{esc(cat["dot"])}"></span>'
            if cat.get("dot")
            else ""
        )
        lines.append(
            f'          <button class="tab" type="button" data-filter="{esc(cat["key"])}" '
            f'aria-pressed="{pressed}">{dot}{esc(cat["label"])}</button>'
        )
    return "\n".join(lines)


def date_label(published: str) -> str:
    _, month, day = published.split("-")
    return f"{int(month)}/{int(day)} 게시"


def render_card(item: dict, index: int, data: dict) -> str:
    no = item["no"]
    cat_labels = {c["key"]: c["label"] for c in data["categories"]}
    cat_label = cat_labels[item["category"]]
    theme = data["badgeThemes"][item["badge"]["theme"]]
    badge_text = item["badge"]["text"]
    badge_plain = badge_text.replace("★", " ").strip()
    search_blob = " ".join(
        part for part in [str(no), item["search"], cat_label, badge_plain] if part
    )
    loading = "eager" if index < 2 else "lazy"
    image = item["image"] if str(item["image"]).startswith("./") else f"./{item['image']}"
    badge_style = f"--bc:{theme['color']};--bbg:{theme['bg']}"
    return f'''        <li>
          <a class="card" data-cat="{esc(item["category"])}" data-search="{esc(search_blob)}" href="{esc(item["url"])}" target="_blank" rel="noopener sponsored">
            <span class="thumb"><img src="{esc(image)}" alt="{esc(item["imageAlt"])}" loading="{loading}"></span>
            <span class="body">
              <span class="meta"><span class="no">NO.{no:02d}</span><span class="tag">{esc(cat_label)}</span><span class="tag">{esc(date_label(item["published"]))}</span><span class="badge badge-{esc(item["badge"]["theme"])}" style="{esc(badge_style)}">{esc(badge_text)}</span></span>
              <span class="name">{esc(item["name"])}</span>
              <span class="foot"><span class="price-check">{esc(item["description"])}</span><span class="cta">지금 가격 확인 <span aria-hidden="true">→</span></span></span>
            </span>
          </a>
        </li>'''


def build() -> None:
    data = load_data()
    items = validate(data)
    template = TEMPLATE_PATH.read_text(encoding="utf-8")

    site = data["site"]
    base_url = site["url"] if site["url"].endswith("/") else site["url"] + "/"
    first_image = str(items[0]["image"]).removeprefix("./")
    og_image = base_url + first_image

    replacements = {
        "{{TITLE}}": esc(site["title"]),
        "{{DESCRIPTION}}": esc(site["description"]),
        "{{URL}}": esc(base_url),
        "{{OG_IMAGE}}": esc(og_image),
        "{{TABS}}": render_tabs(data["categories"]),
        "{{COUNT}}": str(len(items)),
        "{{CARDS}}": "\n\n".join(render_card(it, i, data) for i, it in enumerate(items)),
    }
    output = template
    for token, value in replacements.items():
        if token not in output:
            fail(f"template.html에 {token} 자리표시자가 없습니다.")
        output = output.replace(token, value)
    leftover = re.findall(r"\{\{[A-Z_]+\}\}", output)
    if leftover:
        fail(f"치환되지 않은 자리표시자: {sorted(set(leftover))}")

    OUT_PATH.write_text(output, encoding="utf-8")
    print(f"[build] index.html 생성 완료 — {len(items)}개 상품")
    for it in items:
        print(f"  NO.{it['no']:02d} [{it['category']}] {it['name']} | {it['badge']['text']}")


if __name__ == "__main__":
    build()
