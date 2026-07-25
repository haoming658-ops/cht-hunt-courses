# -*- coding: utf-8 -*-
"""Build complete course_curriculum.md from existing day-XX.html pages."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "course_curriculum.md"

CHAPTERS = [
    ("01-blue-team", "藍隊基礎與防禦生態", "Foundational · 約 8/31–9/11"),
    ("02-cti-foundations", "網路威脅情報基礎（CTI Foundations）", "Foundational · 約 9/14–9/18"),
    ("03-soc-fundamentals", "資安維運中心基礎（SOC）", "Foundational · 約 9/21–10/02"),
    ("04-incident-response", "資安事件應變（Incident Response）", "Intermediate · 約 10/5–10/16"),
    ("05-operationalizing-cti", "CTI 實務營運化", "Intermediate · 約 10/19–10/30"),
    ("07-threat-hunting", "威脅獵捕概論", "Intermediate · 約 11/30–12/11"),
    ("08-red-team-pentest", "紅隊演練與滲透測試基礎", "Intermediate · 約 1/11–1/15"),
    ("09-detection-engineering", "檢測工程概論", "Intermediate · 約 1/18–1/22"),
    ("10-purple-team", "紫隊攻防協同演練", "Intermediate · 約 1/25–2/5"),
    ("12-advanced-cti-osint", "高階 CTI 與公開來源情報", "Advanced · 約 3/15–3/26"),
    ("13-adversary-emulation", "對手模擬演練", "Advanced · 約 3/29–4/9"),
    ("14-dfir-host", "主機數位鑑識", "Advanced · 約 4/12–4/16"),
    ("15-dfir-network", "網路數位鑑識", "Advanced · 約 4/19–4/23"),
    ("16-malware-analysis", "惡意軟體分析與逆向工程", "Advanced · 約 4/26–4/30"),
    ("18-ot-intro", "OT 營運技術概論", "Foundational · OT · 約 5/17–5/21"),
    ("19-ics-attacks", "工控系統攻擊技術", "Foundational · OT · 約 5/24–5/28"),
    ("20-cti-for-ot", "OT 領域網路威脅情報", "Intermediate · OT · 約 5/31–6/4"),
]


def strip_tags(html: str) -> str:
    t = re.sub(r"<br\s*/?>", "／", html)
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"&amp;", "&", t)
    t = re.sub(r"&lt;", "<", t)
    t = re.sub(r"&gt;", ">", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def parse_day(path: Path) -> dict:
    html = path.read_text(encoding="utf-8")
    title_m = re.search(r"<h1[^>]*>\s*Day\s*\d+\s*[·•]\s*(.*?)\s*</h1>", html, re.S | re.I)
    title = strip_tags(title_m.group(1)) if title_m else path.stem

    goals: list[str] = []
    gm = re.search(
        r"<h2>\s*本日目標\s*</h2>\s*<div class=\"panel\">\s*<ul>(.*?)</ul>",
        html,
        re.S,
    )
    if gm:
        goals = [strip_tags(x) for x in re.findall(r"<li>(.*?)</li>", gm.group(1), re.S)]

    concepts = [
        re.sub(r"^\d+\.\s*", "", strip_tags(m.group(1)))
        for m in re.finditer(r'<div class="concept">\s*<h3>(.*?)</h3>', html, re.S)
    ]

    acts: list[str] = []
    am = re.search(
        r"<h2>\s*課堂活動\s*</h2>\s*<div class=\"panel\">\s*<ol>(.*?)</ol>",
        html,
        re.S,
    )
    if am:
        acts = [strip_tags(x) for x in re.findall(r"<li>(.*?)</li>", am.group(1), re.S)]

    checks: list[str] = []
    cm = re.search(r"<h2>\s*自評清單\s*</h2>\s*<ul[^>]*>(.*?)</ul>", html, re.S)
    if cm:
        checks = [strip_tags(x) for x in re.findall(r"<li>(.*?)</li>", cm.group(1), re.S)]

    hw = ""
    hm = re.search(r"<h2>\s*作業.*?</h2>\s*<div class=\"note\">(.*?)</div>", html, re.S)
    if hm:
        hw = strip_tags(hm.group(1))

    return {
        "title": title,
        "goals": [g for g in goals if g],
        "concepts": [c for c in concepts if c],
        "acts": [a for a in acts if a],
        "checks": [c for c in checks if c],
        "hw": hw,
    }


def pad_concepts(title: str, concepts: list[str]) -> list[str]:
    fallback = [
        "「" + title + "」的定義、適用邊界與常見誤解",
        "與獵捕／追蹤／SOC／IR 的協作介面與責任邊界",
        "對應遙測、情報產出或操作檢查點",
        "常見失敗模式、誤判來源與避免方法",
        "本日關鍵詞整理與可行動的下一步",
    ]
    out = list(concepts)
    for f in fallback:
        if len(out) >= 3:
            break
        if f not in out:
            out.append(f)
    while len(out) < 3:
        out.append("複習並筆記本日核心概念，能用自己的話重述")
    return out[:5]


def render_day(gday: int, data: dict, tag: str) -> str:
    title = data["title"]
    if tag == "review":
        title = "階段複習與小專案｜" + title
    elif tag == "capstone":
        title = "總整合專案｜" + title

    goals = data["goals"] or ["掌握本日主題核心能力，並能向同儕清楚說明"]
    concepts = pad_concepts(data["title"], data["concepts"])

    if data["acts"] and data["hw"]:
        practice = "；".join(data["acts"][:3]) + "。另完成作業：" + data["hw"]
    elif data["acts"]:
        practice = "；".join(data["acts"][:3])
    elif data["hw"]:
        practice = data["hw"]
    else:
        practice = "依本日知識點製作一頁筆記（含實例與口訣），並完成對應 HTML 教材章節閱讀與自評。"

    if tag == "review":
        practice = (
            "【階段複習日】回顧本階段所有 Day 的關鍵詞與流程圖；"
            "完成一份小專案：輸出「可交接摘要」或「狩獵假設／情報包」擇一；"
            + practice
        )
    elif tag == "capstone":
        practice = (
            "【總整合專案】整合本課程與先前階段能力，產出完整成品（時間線＋工單＋IOC/TTP＋建議動作＋簡報）；"
            + practice
        )

    checks = data["checks"][:2]
    if not checks:
        checks = [
            "能否不看筆記重述本日 3 個核心知識點？",
            "能否完成實戰任務並指出一個可改進之處？",
        ]
    if len(checks) == 1:
        checks.append("能否把本日概念對應到獵捕或追蹤的日常工作？")

    lines = [
        f"### Day {gday}: {title}",
        "",
        "- **🎯 學習目標**：",
    ]
    for g in goals:
        lines.append(f"  - {g}")
    lines.append("- **📚 知識點拆解**：")
    for i, c in enumerate(concepts, 1):
        lines.append(f"  {i}. {c}")
    lines.extend(
        [
            f"- **💻 實戰任務**：{practice}",
            "- **❓ 自我檢測**：",
        ]
    )
    for q in checks:
        lines.append(f"  - {q}")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    lines: list[str] = []
    lines.append("# CHT 網路獵捕組／追蹤隊 · 完整每日課程大綱")
    lines.append("")
    lines.append("## 📌 課程總覽與學習地圖")
    lines.append("")
    lines.append("- **課程名稱／主題**：CHT 網路獵捕組／追蹤隊專屬訓練路徑（藍隊 → CTI → SOC → IR → 獵捕 → 紅紫隊 → 高階情報／鑑識／惡意程式 → OT）")
    lines.append("- **目標受眾與基礎**：已錄取或即將投入 CHT 獵捕／追蹤相關職務者；建議具備網路基礎，完成 #01 前可先複習 TCP/IP 與日誌概念")
    lines.append("- **總天數／總週期**：共 **125** 個訓練日（對應既有 `courses/**/day-XX.html`；不含 CDC 專屬 #6／#11／#17）")
    lines.append("- **每日預計學習時間**：全日制集訓約 **6–8 小時**（含講授、實作、複習）；若改自學節奏可壓縮為每天 **1.5–3 小時** 精讀教材＋實作")
    lines.append("- **最終學習目標**：能以情報驅動假設、完成狩獵與交接、支援 SOC／IR，並具備紫隊驗證、對手模擬、主機／網路鑑識與 OT CTI 延伸能力")
    lines.append("")
    lines.append("### 階段邏輯")
    lines.append("")
    lines.append("1. **防禦共同語言**（#01–#03）：藍隊生態、CTI 基礎、SOC 作業")
    lines.append("2. **作戰閉環**（#04–#07）：應變 → 情報營運化 → 威脅獵捕")
    lines.append("3. **攻防協同**（#08–#10）：紅隊視角 → 檢測工程 → 紫隊驗證")
    lines.append("4. **深度專精**（#12–#16）：高階 CTI／OSINT、對手模擬、鑑識、惡意程式分析")
    lines.append("5. **OT 延伸**（#18–#20）：工控基礎、攻擊技術、OT 威脅情報")
    lines.append("")
    lines.append("### 節奏約定")
    lines.append("")
    lines.append("- 每章**最後 1 天**標註為「階段複習與小專案」。")
    lines.append("- 全課程最後 **3 天**（#20 Day 3–5）標註為「總整合專案實戰」。")
    lines.append("- 每日詳細教材見對應 `courses/<課程資料夾>/day-XX.html`。")
    lines.append("")
    lines.append("---")
    lines.append("")

    gday = 0
    chapter_no = 0
    total_days_check = 0

    for folder, chapter_title, meta in CHAPTERS:
        chapter_no += 1
        day_files = sorted((ROOT / folder).glob("day-*.html"))
        if not day_files:
            raise SystemExit(f"missing days: {folder}")
        n = len(day_files)
        start = gday + 1
        end = gday + n
        lines.append(f"## 📖 第{chapter_no}章：{chapter_title}（Day {start} - Day {end}）")
        lines.append("")
        lines.append(f"> 級別與時程：{meta} ｜ 教材資料夾：`courses/{folder}/`")
        lines.append("")

        for i, path in enumerate(day_files, 1):
            gday += 1
            total_days_check += 1
            data = parse_day(path)
            tag = "normal"
            # last day of each chapter = review
            if i == n:
                tag = "review"
            # final chapter last 3 days = capstone (overrides review on those days)
            if folder == "20-cti-for-ot" and i >= n - 2:
                tag = "capstone"
            lines.append(render_day(gday, data, tag))

        lines.append("---")
        lines.append("")

    lines.append("## ✅ 完課檢核")
    lines.append("")
    lines.append("- 能否獨立寫出可驗證的狩獵假設並完成一輪查詢與結論？")
    lines.append("- 能否把公開報告轉成 IOC 包＋TTP 摘要＋SOC／管理層各一版產出？")
    lines.append("- 能否完成告警到升級／結案的交接包，並標註給 CTI／Hunt 的回饋？")
    lines.append("- 能否說明紫隊／對手模擬如何回饋檢測覆蓋？")
    lines.append("- 能否說明 OT 與 IT 在監控與情報需求上的差異？")
    lines.append("")
    lines.append(f"<!-- generated days: {total_days_check} -->")
    lines.append("")

    OUT.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"Wrote {OUT} days={total_days_check}")


if __name__ == "__main__":
    main()
