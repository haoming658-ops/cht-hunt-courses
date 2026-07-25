# -*- coding: utf-8 -*-
"""Generate detailed day HTML pages for CHT courses #03–#20."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

LEVEL = {
    "foundational": ("基礎 Foundational", "foundational"),
    "intermediate": ("中階 Intermediate", "intermediate"),
    "advanced": ("高階 Advanced", "advanced"),
    "ot-f": ("基礎 · OT", "foundational"),
    "ot-i": ("中階 · OT", "intermediate"),
}


def esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def day_nav(n_days: int, cur: int) -> str:
    parts = []
    for i in range(1, n_days + 1):
        cls = ' class="current"' if i == cur else ""
        parts.append(f'<a{cls} href="day-{i:02d}.html">D{i}</a>')
    return "\n        ".join(parts)


def ul(items: list[str], checklist: bool = False) -> str:
    cls = ' class="checklist"' if checklist else ""
    return f"<ul{cls}>\n" + "\n".join(f"          <li>{esc(x)}</li>" for x in items) + "\n        </ul>"


def concepts_html(concepts: list[dict]) -> str:
    blocks = []
    for i, c in enumerate(concepts, 1):
        body = "".join(f"<p>{esc(p)}</p>" for p in c.get("paras", []))
        if c.get("bullets"):
            body += "<ul>\n" + "\n".join(f"<li>{esc(b)}</li>" for b in c["bullets"]) + "\n</ul>"
        why = f'<p class="why"><strong>為何重要：</strong>{esc(c["why"])}</p>' if c.get("why") else ""
        blocks.append(
            f'<div class="concept">\n        <h3>{i}. {esc(c["title"])}</h3>\n        {body}\n        {why}\n      </div>'
        )
    return "\n\n      ".join(blocks)


def schedule_html(rows: list[tuple[str, str]]) -> str:
    trs = "\n".join(
        f'        <tr><th>{esc(a)}</th><td>{esc(b)}</td></tr>' for a, b in rows
    )
    return f'<table class="schedule-table">\n{trs}\n      </table>'


def tags_html(tags: list[str]) -> str:
    return "".join(f'<span class="tag">{esc(t)}</span>' for t in tags)


def render_day(course: dict, day: dict, idx: int) -> str:
    n = len(course["days"])
    code = course["code"]
    folder = course["folder"]
    hub = course["hub"]
    level_label, level_class = LEVEL[course["level"]]
    title = day["title"]
    subtitle = day["subtitle"]
    prev_link = (
        f'<a href="day-{idx-1:02d}.html">← Day {idx-1}</a>'
        if idx > 1
        else f'<a href="../{hub}"># {code} 課程首頁</a>'
    )
    if idx < n:
        next_link = f'<a href="day-{idx+1:02d}.html">Day {idx+1} →</a>'
    else:
        nxt = course.get("next_hub")
        next_link = (
            f'<a href="../{nxt}">{esc(course.get("next_label", "下一門"))} →</a>'
            if nxt
            else f'<a href="../{hub}">回課程首頁</a>'
        )

    homework = day.get("homework", "複習本日關鍵詞，並整理半頁筆記帶至次日。")
    closing = day.get("closing_note")

    return f"""<!DOCTYPE html>
<html lang="zh-Hans">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Day {idx} · {esc(title)} · #{code}</title>
  <link rel="stylesheet" href="../styles.css" />
</head>
<body>
  <div class="wrap">
    <nav class="topnav">
      <a class="brand" href="../index.html">CHT <span>Hunt / Track</span></a>
      <div class="nav-links">
        {prev_link}
        <a href="../{hub}">#{code}</a>
        {next_link}
      </div>
    </nav>

    <header class="hero">
      <div class="eyebrow"><span class="badge {level_class}">#{code} {esc(course['short'])}</span></div>
      <h1>Day {idx} · {esc(title)}</h1>
      <p class="subtitle">{esc(subtitle)}</p>
      <div class="day-nav">
        {day_nav(n, idx)}
      </div>
    </header>

    <section>
      <h2>本日目標</h2>
      <div class="panel">
        {ul(day["goals"])}
      </div>
    </section>

    <section>
      <h2>建議時段安排</h2>
      {schedule_html(day["schedule"])}
    </section>

    <section>
      <h2>內容細節</h2>
      {concepts_html(day["concepts"])}
    </section>

    <section>
      <h2>課堂活動</h2>
      <div class="panel">
        <ol>
{chr(10).join(f"          <li>{esc(a)}</li>" for a in day["activities"])}
        </ol>
      </div>
    </section>

    <section>
      <h2>關鍵詞</h2>
      <div class="tag-row">
        {tags_html(day["tags"])}
      </div>
    </section>

    <section>
      <h2>自評清單</h2>
      {ul(day["checklist"], checklist=True)}
    </section>

    <section>
      <h2>作業</h2>
      <div class="note">{esc(homework)}</div>
    </section>
    {f'<section><h2>銜接提示</h2><div class="note">{esc(closing)}</div></section>' if closing else ""}

    <div class="pager">
      {prev_link}
      <a href="../{hub}">回 #{code} 課程首頁</a>
      {next_link}
    </div>
    <p class="footer">#{code} {esc(course["short"])} · Day {idx}/{n} · CHT 網路獵捕組／追蹤隊</p>
  </div>
</body>
</html>
"""


def update_hub(course: dict) -> None:
    hub_path = ROOT / course["hub"]
    text = hub_path.read_text(encoding="utf-8")
    # Build day list section
    links = []
    for i, d in enumerate(course["days"], 1):
        links.append(
            f'        <a class="day" href="{course["folder"]}/day-{i:02d}.html" style="text-decoration:none;color:inherit">'
            f'<div class="n">Day {i}</div><div><h3>{esc(d["title"])} →</h3>'
            f'<p>{esc(d.get("blurb", d["subtitle"][:80]))}</p></div></a>'
        )
    section = (
        "    <section>\n"
        "      <h2>每日詳細內容（點進查看）</h2>\n"
        '      <div class="note" style="margin-bottom:1rem">每日頁含：目標、時段安排、概念講解、課堂活動、關鍵詞、自評清單與作業。</div>\n'
        '      <div class="day-list">\n'
        + "\n".join(links)
        + "\n      </div>\n    </section>"
    )
    # Replace 建議日程大綱 section if present
    pattern = re.compile(
        r"    <section>\s*<h2>建議日程大綱</h2>.*?</section>",
        re.S,
    )
    if pattern.search(text):
        text = pattern.sub(section, text, count=1)
    elif "每日詳細內容" not in text:
        # insert before 核心主題 or 課程目標 after
        text = text.replace(
            "    <section>\n      <h2>核心主題",
            section + "\n\n    <section>\n      <h2>核心主題",
            1,
        )
    # Ensure nav has day 1 link
    if f'{course["folder"]}/day-01.html' not in text.split("nav-links")[1].split("</div>")[0]:
        text = text.replace(
            'href="index.html">總覽</a>',
            f'href="index.html">總覽</a>\n        <a href="{course["folder"]}/day-01.html">從 Day 1 開始</a>',
            1,
        )
    hub_path.write_text(text, encoding="utf-8")


def D(title, subtitle, blurb, goals, schedule, concepts, activities, tags, checklist, homework, closing=None):
    return {
        "title": title,
        "subtitle": subtitle,
        "blurb": blurb,
        "goals": goals,
        "schedule": schedule,
        "concepts": concepts,
        "activities": activities,
        "tags": tags,
        "checklist": checklist,
        "homework": homework,
        "closing_note": closing,
    }


def C(title, paras=None, bullets=None, why=None):
    return {"title": title, "paras": paras or [], "bullets": bullets or [], "why": why}


# ---------------------------------------------------------------------------
# Course content definitions
# ---------------------------------------------------------------------------

COURSES: list[dict] = []

# ===== #03 SOC =====
COURSES.append({
    "code": "03",
    "short": "SOC Fundamentals",
    "folder": "03-soc-fundamentals",
    "hub": "03-soc-fundamentals.html",
    "level": "foundational",
    "next_hub": "04-incident-response.html",
    "next_label": "#04 IR",
    "days": [
        D("SOC 任務與營運模型", "監控範圍、服務目錄、與 NOC／IT／業務介面；弄清 SOC 賣的是什麼服務。",
          "監控範圍、服務目錄、與 NOC／IT／業務介面。",
          ["說明 SOC 的任務、服務目錄與不在範圍項目", "畫出與 NOC／IT／業務／Hunt／CTI 的介面", "理解輪班、SLA、升級矩陣的目的", "對照 CHT 獵捕／追蹤與 SOC 的協作點"],
          [("上午 1", "SOC 為何存在：風險、合規、客戶信任；服務目錄工作坊"),
           ("上午 2", "組織：L1／L2／L3、Follow-the-sun、On-call"),
           ("下午 1", "介面與 RACI：NOC、IT、IR、Hunt、CTI、業務"),
           ("下午 2", "SLA／OLA 與升級矩陣設計練習"),
           ("收斂", "繪製你單位理想協作圖")],
          [C("SOC 核心任務", bullets=["持續監控與告警處理", "初判、分流、升級", "營運度量與內容回饋", "不是取代 IR／Hunt，而是第一道持續防線"]),
           C("服務目錄思維", paras=["寫清：監控哪些資產、哪些告警類型、回應時限、不處理什麼。避免變成「什麼都接、什麼都慢」。"]),
           C("分層模型", bullets=["L1：分流、enrich、已知 Playbook", "L2：深度調查、關聯、短應變", "L3／專家：複雜入侵、檢測工程、威脅主題"], why="獵捕常與 L2／L3 交手；CTI 多服務各層 enrichment 與主題。"),
           C("介面失敗常見樣態", bullets=["NOC 當資安、資安當客服", "升級無門檻或門檻過高", "Hunt 發現無人接手"])],
          ["寫一頁 SOC 服務目錄（含不在範圍）", "扮演業務投訴「為何沒擋到釣魚」：SOC 如何回應邊界", "畫升級矩陣：誰、何時、用什麼頻道"],
          ["Service Catalog", "Tiering", "SLA", "RACI", "On-call"],
          ["能說出 L1／L2 差異", "能列出至少三個介面角色", "能解釋 SLA 與升級關係", "知道 Hunt 不是 SOC 的加班別名"],
          "列出你認為 SOC 最常誤升級給 IR 的 5 種告警類型，明日討論資料品質時會用到。"),
        D("資料來源與正規化", "日誌 ingestion、解析、時間戳、資產對照表——沒有好資料就沒有好 SOC。",
          "日誌 ingestion、解析、時間戳、資產對照表重要性。",
          ["說明 ingestion→parse→normalize→enrich 鏈", "理解時間同步與資產對照對調查的影響", "能指出資料缺口如何造成 FN／FP", "提出「最低必要欄位」清單概念"],
          [("上午 1", "資料管線概覽與失敗點"), ("上午 2", "解析與正規化；常見欄位模型"),
           ("下午 1", "時間戳、時區、NTP；資產 CMDB 對照"), ("下午 2", "覆蓋率練習：哪些來源進 SIEM？"), ("收斂", "資料契約觀念")],
          [C("為什麼 SOC 先談資料", paras=["告警再漂亮，欄位缺來源 IP／使用者／主機名就無法調查。"]),
           C("正規化", bullets=["不同設備欄位名統一", "嚴重度映射", "保留原始訊息以利覆核"]),
           C("資產對照", paras=["IP→主機→負責人→資料敏感度。沒有對照，嚴重度全憑感覺。"], why="Hunt／CTI 同樣依賴覆蓋率與資產脈絡。"),
           C("常見坑", bullets=["抽樣丟日誌", "時間漂移", "解析失敗變 raw dump", "重複 ingestion 造成重複告警"])],
          ["畫一條日誌從設備到告警的路徑，標三個可能斷點", "設計 Windows 登入事件「最低欄位」", "討論：OT／雲端日誌進 SOC 的特殊挑戰"],
          ["Ingestion", "Parsing", "Normalization", "NTP", "Asset Context"],
          ["能解釋正規化目的", "能舉時間戳錯誤後果", "能說明資產對照價值", "知道 raw 保留為何重要"],
          "用自己的話比較「搜尋」與「關聯規則」差異；準備明日 SIEM 操作。"),
        D("SIEM 操作基礎", "搜尋語法概念、儀表板、案例／工單系統串接——會找、會存、會交。",
          "搜尋語法概念、儀表板、案例／工單系統串接。",
          ["用時間窗＋實體樞紐完成基本調查搜尋", "理解儀表板用途與噪音風險", "把搜尋結果轉成工單欄位", "知道儲存搜尋／報告的營運價值"],
          [("上午 1", "SIEM 心智模型：索引、時間、實體"), ("上午 2", "查詢模式：篩選、統計、稀有值"),
           ("下午 1", "儀表板與 Use Case 導航"), ("下午 2", "工單串接與證據連結"), ("收斂", "個人查詢速查表")],
          [C("調查三軸", bullets=["時間窗", "實體（使用者／主機／IP／哈希）", "行為（登入／執行／連線）"]),
           C("查詢思維（語法中立）", paras=["先縮小範圍再深挖；先確認資料在不在，再談攻擊。"]),
           C("儀表板", paras=["給態勢與入口；不是唯一真相。過度儀表板化會忽略長尾。"]),
           C("與工單", paras=["查詢字串、事件 ID、截圖、時間範圍必須可重現。"], why="交接給 Hunt／IR 時，可重現性決定信任。")],
          ["限時：從告警字段寫出三步搜尋計畫", "把壞儀表板改成「可行動」版本", "同儕互評工單是否可續查"],
          ["SIEM", "Pivot", "Time Window", "Dashboard", "Reproducibility"],
          ["能口述調查三軸", "能寫可重現查詢步驟", "知道儀表板限制", "能把結果鏈到工單"],
          "思考 Severity 與 Priority 差異，寫一例「高嚴重度但低優先」與相反例子。"),
        D("告警分流與嚴重度", "Severity／Priority；快速淘汰噪音；保留證據鏈。",
          "Severity／Priority；快速淘汰噪音；保留證據鏈。",
          ["正確區分嚴重度與處理優先級", "執行分流：關閉／觀察／調查／升級", "在快速處理時仍保留關鍵證據", "識別告警疲勞徵兆並提出調校回饋"],
          [("上午 1", "Severity vs Priority；業務脈絡"), ("上午 2", "分流決策樹與常見偏差"),
           ("下午 1", "噪音淘汰技巧與禁忌"), ("下午 2", "實作排隊告警演練"), ("收斂", "個人分流口訣")],
          [C("Severity vs Priority", bullets=["Severity：潛在危害本質", "Priority：現在要不要插隊（含資產、活躍攻擊、SLA）"]),
           C("分流結果", bullets=["False Positive 結案（附理由）", "Benign True Positive", "需調查", "升級 IR／Hunt／CTI"]),
           C("證據鏈最低限", paras=["不要為了速度刪掉原始事件連結與時間窗。"], why="錯誤結案比慢結案更傷。"),
           C("回饋檢測", paras=["重複 FP 要進調校隊列，而不是默默關閉。"])],
          ["決策樹填空", "10 則模擬告警限時分流", "寫一則「我為何不升級」的標準句型"],
          ["Triage", "Severity", "Priority", "Alert Fatigue", "Evidence"],
          ["能區分 Severity／Priority", "能列出分流四種結果", "知道何時必須留證據", "能把 FP 轉成調校請求"],
          "預習惡意網域／哈希／異常登入調查要點各 5 行。"),
        D("常見告警類型實作（一）", "惡意網域／哈希、異常登入、大量失敗驗證等網路與身分類告警。",
          "惡意網域／哈希、異常登入、大量失敗驗證等。",
          ["完成網域／哈希類告警的 enrichment 與初判", "調查異常登入與失敗驗證暴增", "寫出可移交摘要", "分辨封鎖、監控、升級的決策點"],
          [("上午 1", "惡意網域／URL 調查路徑"), ("上午 2", "文件哈希與沙箱摘要解讀"),
           ("下午 1", "登入異常與噴灑／爆破模式"), ("下午 2", "實作工單＋決策"), ("收斂", "類型速查卡")],
          [C("網域／URL", bullets=["首次見？誰在查？代理分類？內外部？", "急著全網封鎖前先評估誤殺"]),
           C("哈希", bullets=["盛行度、簽章、沙箱行為、內部命中數"]),
           C("登入類", bullets=["成功／失敗序列", "來源罕見性", "帳號類型", "是否 MFA"]),
           C("決策", paras=["IOC 命中≠入侵成功；要看後續行為。"], why="CTI 提供的 IOC 需搭配行為才可升級。")],
          ["各完成 1 則網域、1 則登入完整工單", "討論誤封鎖業務域名的後果", "設計「失敗驗證」門檻"],
          ["Domain Alert", "Hash Reputation", "Brute Force", "Password Spray", "Enrichment"],
          ["能跑完網域調查路徑", "能解讀基礎沙箱摘要", "能描述噴灑特徵", "能寫移交摘要"],
          "預習端點程序樹與郵件威脅初判要點。"),
        D("常見告警類型實作（二）", "端點可疑程序、腳本、持久化；郵件威脅初判。",
          "端點可疑程序、腳本、持久化；郵件威脅初判。",
          ["解讀 EDR 程序樹與腳本編碼跡象", "初判常駐相關告警", "處理郵件釣魚／惡意附件告警", "決定隔離、重映像或僅觀察的條件"],
          [("上午 1", "EDR 告警解剖：進程、命令列、用戶"), ("上午 2", "腳本／LOLBins 情境"),
           ("下午 1", "常駐告警與郵件威脅"), ("下午 2", "綜合案例：郵件→端點"), ("收斂", "類型速查卡 #2")],
          [C("程序樹紅旗", bullets=["辦公軟體生出腳本引擎", "罕見路徑、臨時目錄、編碼參數"]),
           C("常駐告警", paras=["新排程／服務／Run Key：先看是否變更窗口與負責人。"]),
           C("郵件", bullets=["收件人、類似活動、點擊／下載後行為", "與 CTI 釣魚主題比對"]),
           C("圍堵邊界", paras=["L2 可隔離單機；大範圍與複雜入侵交 IR。"], why="SOC 要敢升級，也要敢在職權內止血。")],
          ["程序樹判讀接力", "郵件＋端點串案", "寫隔離前後檢查清單"],
          ["Process Tree", "LOLBins", "Persistence Alert", "Phishing", "Isolation"],
          ["能指出程序樹紅旗", "能初判常駐告警", "能串郵件與端點", "知道隔離權限邊界"],
          "列出 enrichment 你會查的外部／內部來源各 4 項。"),
        D("Enrichment 與情報串接", "WHOIS、沙箱、TIP、內部歷史命中；避免過度依賴單一來源。",
          "WHOIS、沙箱、TIP、內部歷史命中；避免過度依賴單一來源。",
          ["建立標準 enrichment 清單", "串接 TIP／CTI 產出並標置信度", "用內部歷史命中判斷相關性", "避免單一來源定論"],
          [("上午 1", "Enrichment 清單與順序"), ("上午 2", "外部情報與陷阱"),
           ("下午 1", "TIP／Watchlist 使用"), ("下午 2", "與 CTI 回饋格式"), ("收斂", "反依賴口訣")],
          [C("標準 enrichment", bullets=["資產／身分脈絡", "內部歷史", "威脅情報", "沙箱／重放（若需要）"]),
           C("單一來源風險", paras=["一個商業情報標籤不足以下封鎖令。"]),
           C("內部命中", paras=["同指標過去是否 FP？是否已事件化？"], why="這是 SOC 給 CTI 最好的回饋原料。"),
           C("寫回 CTI", bullets=["有用／誤報／過期／需更多脈絡"])],
          ["為三種告警寫 enrichment 順序卡", "故意給衝突情報，練習如何下筆", "設計給追蹤隊的回饋勾選表"],
          ["Enrichment", "TIP", "Watchlist", "Corroboration", "Feedback"],
          ["能背出 enrichment 順序", "能處理衝突情報", "能回饋 CTI", "不單靠一個標籤定案"],
          "思考哪些步驟可自動化、哪些必須人工，列 5 項。"),
        D("Playbook 與自動化入門", "SOAR 概念、人工與自動邊界、變更管控。",
          "SOAR 概念、人工與自動邊界、變更管控。",
          ["閱讀並執行簡易 Playbook", "區分可自動與必須人工步驟", "理解 SOAR 失敗與變更管控", "能提出一則自動化候選"],
          [("上午 1", "Playbook 結構：觸發、步驟、決策、結束"), ("上午 2", "實作走讀 2 則 Playbook"),
           ("下午 1", "SOAR 能力與風險（誤封鎖）"), ("下午 2", "設計自動化候選＋護欄"), ("收斂", "變更流程")],
          [C("好 Playbook", bullets=["清楚進入條件", "明確決策點", "證據要求", "升級條件"]),
           C("自動化護欄", paras=["先建議後執行、白名單、回滾、審計日誌。"]),
           C("變更管控", paras=["Playbook 也是程式：要版本、測試、擁有者。"], why="自動化放大效率也放大錯誤。")],
          ["改寫模糊 Playbook 為可執行版", "找出 3 個不該自動的步驟", "模擬自動封鎖誤殺桌面推演"],
          ["Playbook", "SOAR", "Guardrails", "Change Control", "Human-in-the-loop"],
          ["能執行 Playbook", "能辨不可自動步驟", "能提護欄", "知道要版本管理"],
          "複習 MTTA／MTTR 定義，並想一個漏報回溯例子。"),
        D("升級、交接與度量", "MTTA／MTTR、漏報回溯、與 IR／Hunt 的 RACI。",
          "MTTA／MTTR、漏報回溯、與 IR／Hunt 的 RACI。",
          ["正確使用升級條件與交接包", "解釋 MTTA／MTTR 及濫用方式", "參與漏報回溯的基本提問", "寫清與 IR／Hunt／CTI 的 RACI"],
          [("上午 1", "升級矩陣精修與交接包模板"), ("上午 2", "度量：好指標與虛榮指標"),
           ("下午 1", "漏報回溯流程"), ("下午 2", "RACI 工作坊"), ("收斂", "個人升級句型")],
          [C("交接包", bullets=["時間線", "影響實體", "已做動作", "未決問題", "建議下一步"]),
           C("度量", bullets=["MTTA／MTTR", "FP 率", "升級準確率", "不是只看結案件數"]),
           C("漏報回溯", paras=["從事件回推：沒資料？沒規則？沒人看？", "why", "這直接餵給檢測工程與 Hunt 主題。"),
           C("RACI", paras=["寫清 Responsible／Accountable，避免雙主責或無主責。"])],
          ["寫一包可給 IR 的交接", "挑虛榮指標並改成行動指標", "漏報情境根因分類"],
          ["Escalation", "MTTA", "MTTR", "Missed Detection", "RACI"],
          ["能寫交接包", "能解釋 MTTA／MTTR", "能參與回溯提問", "能畫 RACI"],
          "準備明日綜合演練：複習分流、enrichment、升級條件。"),
        D("情境演練與複習", "完整工單從告警到結案；寫出可移交 CTI／Hunt 的摘要。",
          "完整工單從告警到結案；寫出可移交 CTI／Hunt 的摘要。",
          ["獨立完成告警→結案或升級全流程", "產出給 CTI／Hunt 的可消費摘要", "通過 SOC 基礎測驗", "列出個人進 #04 IR 的預習缺口"],
          [("上午 1", "速複習海報牆"), ("上午 2", "測驗"),
           ("下午 1", "注入多告警情境演練"), ("下午 2", "移交摘要發表＋回饋"), ("收斂", "銜接 #04")],
          [C("演練成功標準", bullets=["分流合理", "enrichment 完整", "文件可續查", "該升則升"]),
           C("給 Hunt 的摘要", paras=["假設、範圍、已查什麼、資料缺口"]),
           C("給 CTI 的摘要", paras=["相關 IOC／TTP、內部命中、需要的情報問題"], why="SOC 是情報與狩獵的重要回饋節點。")],
          ["雙軌演練：一結案一升級", "互評移交摘要", "填 90 天 SOC 協作練習清單"],
          ["End-to-End Case", "Handoff Summary", "Quality Bar", "Feedback to CTI/Hunt"],
          ["能跑完端到端", "能寫兩種移交摘要", "知道自己弱項", "清楚 #04 要學什麼"],
          "預習 NIST 應變生命週期；帶著「SOC 何時變 IR」的問題進 #04。",
          "完訓後持續：每週跟值一次告警思維練習（即使用的是模擬資料）。"),
    ],
})

print("Course 03 defined, continuing in part 2...")
