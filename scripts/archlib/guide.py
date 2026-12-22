"""Task-oriented front page. Availability and evidence come from the architecture model."""
from .render import esc

# Eagle AI wordmark from sandbox-fullstack 03fa07c, frontend/public/hub/logo-word-dark.svg.
# Geometry matches Foundations / Logo. Use the inverse surface-base color from Storybook.
WORDMARK = """<svg viewBox="0 0 104 25" fill="#f5f1ec" role="img" aria-label="Eagle AI">
<path d="M18.692 1.5H25.6446C28.0481 1.5 30 3.47185 30 5.9H16.9337L18.692 1.5Z"/>
<path d="M15.1714 10.2999H4.35542C1.95188 10.2999 0 8.32805 0 5.8999H16.9337L15.1754 10.2999H15.1714Z"/>
<path d="M11.6548 19.1H7.9406C5.53705 19.1 3.58517 17.1281 3.58517 14.7H13.4131L11.6548 19.1Z"/>
<path d="M15.1714 10.3H22.1239C24.5275 10.3 26.4794 12.2719 26.4794 14.7H13.4131L15.1714 10.3Z"/>
<path d="M11.6548 19.1001H18.6073C21.0109 19.1001 22.9628 21.0719 22.9628 23.5001H9.89648L11.6548 19.1001Z"/>
<path d="M39.58 20.24C38.6333 20.24 37.7933 20.0267 37.06 19.6C36.3267 19.16 35.7533 18.56 35.34 17.8C34.9267 17.0267 34.72 16.1333 34.72 15.12C34.72 14.0933 34.92 13.1933 35.32 12.42C35.7333 11.6467 36.2933 11.04 37 10.6C37.72 10.16 38.5533 9.94 39.5 9.94C40.4333 9.94 41.24 10.14 41.92 10.54C42.6133 10.94 43.1467 11.5 43.52 12.22C43.9067 12.94 44.1 13.7867 44.1 14.76V15.46L35.72 15.48L35.76 14.22H42.22C42.22 13.4067 41.9733 12.7533 41.48 12.26C40.9867 11.7667 40.3267 11.52 39.5 11.52C38.8733 11.52 38.3333 11.66 37.88 11.94C37.44 12.2067 37.1 12.6067 36.86 13.14C36.6333 13.66 36.52 14.2867 36.52 15.02C36.52 16.1933 36.7867 17.1 37.32 17.74C37.8533 18.3667 38.62 18.68 39.62 18.68C40.3533 18.68 40.9533 18.5333 41.42 18.24C41.8867 17.9467 42.2 17.52 42.36 16.96H44.12C43.88 18 43.3667 18.8067 42.58 19.38C41.7933 19.9533 40.7933 20.24 39.58 20.24ZM48.9622 20.24C47.9222 20.24 47.1022 19.9667 46.5022 19.42C45.9155 18.8733 45.6222 18.16 45.6222 17.28C45.6222 16.3867 45.9422 15.6733 46.5822 15.14C47.2222 14.5933 48.1155 14.2733 49.2622 14.18L52.3422 13.94V13.66C52.3422 13.1133 52.2422 12.68 52.0422 12.36C51.8422 12.0267 51.5689 11.7933 51.2222 11.66C50.8755 11.5133 50.4822 11.44 50.0422 11.44C49.2555 11.44 48.6422 11.6067 48.2022 11.94C47.7755 12.26 47.5622 12.72 47.5622 13.32H45.9222C45.9222 12.64 46.0955 12.0467 46.4422 11.54C46.7889 11.0333 47.2755 10.64 47.9022 10.36C48.5422 10.08 49.2822 9.94 50.1222 9.94C50.9355 9.94 51.6422 10.0867 52.2422 10.38C52.8555 10.66 53.3289 11.0933 53.6622 11.68C54.0089 12.2533 54.1822 12.98 54.1822 13.86V20H52.5822L52.3822 18.42C52.1289 18.98 51.6889 19.4267 51.0622 19.76C50.4489 20.08 49.7489 20.24 48.9622 20.24ZM49.5022 18.78C50.3955 18.78 51.0955 18.5133 51.6022 17.98C52.1089 17.4333 52.3622 16.7 52.3622 15.78V15.26L49.8622 15.46C49.0355 15.54 48.4355 15.7333 48.0622 16.04C47.7022 16.3467 47.5222 16.74 47.5222 17.22C47.5222 17.74 47.6955 18.1333 48.0422 18.4C48.4022 18.6533 48.8889 18.78 49.5022 18.78ZM56.1658 14.86C56.1658 13.94 56.3524 13.1133 56.7258 12.38C57.0991 11.6333 57.6324 11.04 58.3258 10.6C59.0191 10.16 59.8391 9.94 60.7858 9.94C61.6658 9.94 62.4191 10.1533 63.0458 10.58C63.6724 10.9933 64.1191 11.5733 64.3858 12.32L64.1458 12.58L64.3458 10.22H66.0258V19.6C66.0258 20.6267 65.8258 21.5133 65.4258 22.26C65.0258 23.02 64.4591 23.6067 63.7258 24.02C62.9924 24.4333 62.1258 24.64 61.1258 24.64C59.7924 24.64 58.6991 24.2867 57.8458 23.58C56.9924 22.8733 56.4724 21.9 56.2858 20.66H58.1658C58.2858 21.38 58.6058 21.94 59.1258 22.34C59.6458 22.74 60.3124 22.94 61.1258 22.94C62.0458 22.94 62.7791 22.66 63.3258 22.1C63.8858 21.5533 64.1658 20.8133 64.1658 19.88V17.12L64.4058 17.38C64.1524 18.1133 63.6924 18.6933 63.0258 19.12C62.3591 19.5333 61.5858 19.74 60.7058 19.74C59.7724 19.74 58.9658 19.5267 58.2858 19.1C57.6058 18.66 57.0791 18.0733 56.7058 17.34C56.3458 16.6067 56.1658 15.78 56.1658 14.86ZM58.0458 14.82C58.0458 15.4333 58.1658 15.9867 58.4058 16.48C58.6591 16.9733 59.0058 17.3667 59.4458 17.66C59.8991 17.9533 60.4258 18.1 61.0258 18.1C61.6658 18.1 62.2124 17.96 62.6658 17.68C63.1191 17.4 63.4658 17.0133 63.7058 16.52C63.9591 16.0267 64.0858 15.46 64.0858 14.82C64.0858 14.18 63.9658 13.62 63.7258 13.14C63.4858 12.66 63.1391 12.28 62.6858 12C62.2324 11.72 61.6858 11.58 61.0458 11.58C60.4191 11.58 59.8791 11.7267 59.4258 12.02C58.9858 12.3133 58.6458 12.7067 58.4058 13.2C58.1658 13.68 58.0458 14.22 58.0458 14.82ZM70.6589 20H68.7789V5.28H70.6589V20ZM77.6464 20.24C76.6997 20.24 75.8597 20.0267 75.1264 19.6C74.3931 19.16 73.8197 18.56 73.4064 17.8C72.9931 17.0267 72.7864 16.1333 72.7864 15.12C72.7864 14.0933 72.9864 13.1933 73.3864 12.42C73.7997 11.6467 74.3597 11.04 75.0664 10.6C75.7864 10.16 76.6197 9.94 77.5664 9.94C78.4997 9.94 79.3064 10.14 79.9864 10.54C80.6797 10.94 81.2131 11.5 81.5864 12.22C81.9731 12.94 82.1664 13.7867 82.1664 14.76V15.46L73.7864 15.48L73.8264 14.22H80.2864C80.2864 13.4067 80.0397 12.7533 79.5464 12.26C79.0531 11.7667 78.3931 11.52 77.5664 11.52C76.9397 11.52 76.3997 11.66 75.9464 11.94C75.5064 12.2067 75.1664 12.6067 74.9264 13.14C74.6997 13.66 74.5864 14.2867 74.5864 15.02C74.5864 16.1933 74.8531 17.1 75.3864 17.74C75.9197 18.3667 76.6864 18.68 77.6864 18.68C78.4197 18.68 79.0197 18.5333 79.4864 18.24C79.9531 17.9467 80.2664 17.52 80.4264 16.96H82.1864C81.9464 18 81.4331 18.8067 80.6464 19.38C79.8597 19.9533 78.8597 20.24 77.6464 20.24ZM92.595 20.24C91.555 20.24 90.735 19.9667 90.135 19.42C89.5483 18.8733 89.255 18.16 89.255 17.28C89.255 16.3867 89.575 15.6733 90.215 15.14C90.855 14.5933 91.7483 14.2733 92.895 14.18L95.975 13.94V13.66C95.975 13.1133 95.875 12.68 95.675 12.36C95.475 12.0267 95.2017 11.7933 94.855 11.66C94.5083 11.5133 94.115 11.44 93.675 11.44C92.8883 11.44 92.275 11.6067 91.835 11.94C91.4083 12.26 91.195 12.72 91.195 13.32H89.555C89.555 12.64 89.7283 12.0467 90.075 11.54C90.4217 11.0333 90.9083 10.64 91.535 10.36C92.175 10.08 92.915 9.94 93.755 9.94C94.5683 9.94 95.275 10.0867 95.875 10.38C96.4883 10.66 96.9617 11.0933 97.295 11.68C97.6417 12.2533 97.815 12.98 97.815 13.86V20H96.215L96.015 18.42C95.7617 18.98 95.3217 19.4267 94.695 19.76C94.0817 20.08 93.3817 20.24 92.595 20.24ZM93.135 18.78C94.0283 18.78 94.7283 18.5133 95.235 17.98C95.7417 17.4333 95.995 16.7 95.995 15.78V15.26L93.495 15.46C92.6683 15.54 92.0683 15.7333 91.695 16.04C91.335 16.3467 91.155 16.74 91.155 17.22C91.155 17.74 91.3283 18.1333 91.675 18.4C92.035 18.6533 92.5217 18.78 93.135 18.78ZM100.419 20V10.22H102.299V20H100.419ZM101.339 7.9C101.005 7.9 100.712 7.78 100.459 7.54C100.219 7.28667 100.099 6.99333 100.099 6.66C100.099 6.31333 100.219 6.02 100.459 5.78C100.712 5.54 101.005 5.42 101.339 5.42C101.685 5.42 101.979 5.54 102.219 5.78C102.459 6.02 102.579 6.31333 102.579 6.66C102.579 6.99333 102.459 7.28667 102.219 7.54C101.979 7.78 101.685 7.9 101.339 7.9Z"/>
</svg>"""

# SVG line icons share a 24-unit grid. They identify tasks, never verification status.
ICONS = {
    "proposal": "M4 3h16a1 1 0 011 1v12a1 1 0 01-1 1H10l-6 4v-4H3V4z M7 8h10 M7 12h6",
    "review": "M8 7l-5 5 5 5 M16 7l5 5-5 5 M14 4l-4 16",
    "qa": "M9 5H5v16h14V5h-4 M9 3h6v4H9z M8 13l3 3 5-6",
    "classify": "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
    "contract": "M14 3H5v18h14V8z M14 3v6h5 M9 12h6 M9 16h4",
    "inspect": "M2 17h20v3H2z M4 17v-2a8 8 0 0116 0v2 M10 11V4h4v7",
    "lab": "M9 3h6 M10 3v6L3 20q0 1 2 1h14q2 0 2-1L14 9V3 M7 14h10",
    "product": "M12 2l9 5v10l-9 5-9-5V7z M3 7l9 5 9-5 M12 12v10",
    "copy": "M8 8h12v13H8z M15 5V3H4v13h1",
    "next": "M9 6l6 6-6 6",
}


def icon(name):
    return ('<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="%s"/></svg>' % ICONS[name])


def snippet(value):
    return ('<div class="snippet"><pre><code>%s</code></pre>'
            '<button type="button" class="copy">%s<span aria-live="polite">複製</span></button></div>'
            % (esc(value), icon("copy")))


# The Slack and GitLab guides describe the trigger, output and human handoff.
TEAM = (
    ("proposal", "把討論整理成提案", "Slack · 1GO", "qa.proposal-agent",
     "在 Slack 的需求討論串請 1GO 整理重點，讓團隊逐項確認還沒定案的內容。",
     [("找到原討論串", "在 1GO 可讀取的頻道，選擇已有需求背景的討論串。"),
      ("請 1GO 分析需求", "在原串提及 1GO，輸入下方關鍵字後送出。", "proposal"),
      ("確認需求", "1GO 會在原串貼出摘要。若有追問，直接按卡片上的選項回答。")],
     "送出後團隊看得到回覆。需要工程細節時，rd proposal 會貼到研發頻道。",
     "Hermes 接收 Slack 訊息，proposal_slack.py 啟動 proposal_agent.py，由 Claude Code 分析內容。",
     "L1.qa-mr"),
    ("review", "審查程式變更", "GitLab · 合併請求", "qa.mr-agent",
     "開發人員送出合併請求（MR）後，團隊可以從 GitLab 和 Slack 查看審查意見。",
     [("建立合併請求", "在已接入審查的 GitLab 專案開啟 MR，說明改動與測試方式。"),
      ("等候自動審查", "GitLab 事件或定時檢查會觸發審查，無需在 Slack 下指令。"),
      ("核對意見", "從 MR 查看審查內容，或在 Slack 審查卡查看結果，再由負責人決定是否合併。")],
     "審查品質尚未量測。沒有收到卡片時，請到 GitLab 確認，勿直接視為通過。",
     "mr_agent.py 接收 webhook 或每兩分鐘輪詢，去除重複事件後呼叫 Claude Code／Codex。", "L1.qa-mr"),
    ("qa", "複驗已修正的問題", "測試站 · 部署事件", "qa.reqa-agent",
     "新版部署後，系統會依工單的複驗方法操作測試站，留下畫面與判斷依據。",
     [("備妥工單", "寫清楚重現步驟和預期結果，讓測試人員知道怎樣才算修好。"),
      ("等待新版上站", "部署事件通過篩選，且確認新版已上站後才會複驗。無法確認時會排入補掃。"),
      ("查看工單紀錄", "檢查複驗證據與結果。規則會決定結案、重開、保留原狀或交給人處理。")],
     "新規則仍待真實部署事件走完流程。證據不足時，請由 QA 人員確認。",
     "部署事件經 pipeline filter、after-deploy 檢查，再由 Hermes 操作瀏覽器。Codex 判讀證據，程式套用處理規則。", "L3.reqa-decision"),
)

SAMPLES = (
    ("classify", "辨識施工工種", "工種分類", "用虛構的施工描述找出對應工種，供後續選擇規則。",
     [("A-classify", "分類結果", "INFORMATIONAL", False)], "L1.cdc"),
    ("contract", "檢查合約規則衝突", "合約檢查", "比對範例合約與候選規則。遇到衝突時，把差異交給人決定。",
     [("B-contract-review", "規則衝突", "CONFLICT", True)], "L2.contract-review"),
    ("inspect", "判讀現場查驗結果", "現場查驗", "用虛構的查驗紀錄比對候選規則。試跑不同情境，觀察何時需要人工判讀。",
     [("C-field-pass", "符合", "PASS", False), ("C-field-fail", "不符合", "FAIL", False),
      ("C-field-missing-evidence", "缺少證據", "UNKNOWN", True), ("C-field-conflict", "資料衝突", "CONFLICT", True)],
     "L3.air-run-lifecycle"),
)


def _demo(case, label, expected, human):
    command = ("# 在 agent-runner-lab 所在的上層目錄執行（Mac mini 上的本機 repo）\n"
               "cd agent-runner-lab &&\n"
               "python3 runner/air.py run journeys/%s.request.json \\\n  --env env/eval-synthetic.json" % case)
    key = "disposition" if case == "A-classify" else "verdict"
    outcome = "COMPLETED_NEEDS_HUMAN" if human else "COMPLETED"
    return ('<div class="demo"><strong>%s</strong>%s<div class="result">預期 <code>%s = %s</code>'
            '<br><code>task_outcome = %s</code> · %s</div></div>'
            % (esc(label), snippet(command), key, expected, outcome, "交由人員確認" if human else "僅提供參考"))


def _engineering(c, note, href, verification):
    evidence = c.get("status_basis") or "，".join(c["known_limitations"]) or c["summary"]
    return ('<details class="technical"><summary>工程細節與驗證範圍</summary><p>%s</p>'
            '<p><code>%s</code> · <code>%s</code></p><p>%s　%s</p>'
            '<a href="%s.html">查看執行流程 →</a>　<a href="components.html">元件與證據 →</a></details>'
            % (note, esc(c["id"]), esc(c["commit"][:7]), verification, esc(evidence), href))


def _tasks(A, ver):
    for key, title, source, cid, desc, steps, caution, note, href in TEAM:
        c = A.comps[cid]
        body = '<ol>' + "".join('<li><b>%s</b><p>%s</p>%s</li>' % (
            s[0], s[1], snippet(s[2]) if len(s) > 2 else "") for s in steps) + '</ol>'
        yield key, title, source, c, desc, body, caution, _engineering(c, note, href, ver(c))
    c = A.comps["air.runner"]
    for key, title, source, desc, cases, href in SAMPLES:
        body = ('<p class="prereq">在備有獨立執行器（AIR）與可攜套件的 Mac 上開啟終端機。以下指令使用 Python 3、合成案例與模擬模型。'
                '每次執行會在 <code>runs/</code> 建立新目錄。</p>' +
                ''.join(_demo(*case) if i == 0 else '<details><summary>試跑%s</summary>%s</details>' %
                        (case[1], _demo(*case)) for i, case in enumerate(cases)))
        caution = '即使 status 顯示 COMPLETED，仍要看 task_outcome 是否要求人工處理。請勿代入真實案場資料或用於正式驗收。'
        note = ('從輸出的 <code>run_dir</code> 找到 <code>receipt.json</code>。在專案根目錄執行 '
                '<code>python3 runner/air.py verify-receipt "&lt;run_dir&gt;/receipt.json"</code>，'
                '把 &lt;run_dir&gt; 換成實際路徑。<code>ok: true</code> 只代表回執格式與雜湊相符。')
        yield key, title, "AIR · " + source, c, desc, body, caution, _engineering(c, note, href, ver(c))


def guide(A, dep, ver, life):
    def phase(symbol, title, status):
        return '<div><i>%s</i><span>%s<b>%s</b></span></div>' % (icon(symbol), title, status)

    team_status = {dep(A.comps[row[3]]) for row in TEAM}
    phases = (phase("proposal", "團隊工具", next(iter(team_status)) if len(team_status) == 1 else "依任務查看") +
              phase("lab", "營建 Runner", dep(A.comps["air.runner"])) +
              phase("product", "產品整合", life(A.comps["target.product-agent-runtime"])))
    out = ['<div class="intro"><div><h2>Agent Harness</h2>'
           '<p>Hermes 接收 Slack 和 GitLab 的任務，安排 AI 整理提案、審查程式或在部署後複驗。'
           '營建任務可在 Mac 上獨立試跑。</p></div><div class="phases">%s</div></div>' % phases,
           '<div class="workspace"><h2>想做什麼？</h2>']
    for key, title, source, c, desc, body, caution, tech in _tasks(A, ver):
        if key in ("proposal", "classify"):
            out.append('<h3>%s</h3>' % ("團隊工作" if key == "proposal" else "營建實驗 · 合成資料"))
        out.append(('<a class="task" href="#%s" data-task="%s" aria-controls="task-%s">%s<span>%s<small>%s</small></span>%s</a>'
                    '<article id="task-%s" aria-label="%s"><div class="overline">%s　·　%s　·　%s</div>'
                    '<h2>%s</h2><p>%s</p>%s<div class="caution">%s</div>%s</article>') % (
            key, key, key, icon(key), title, source, icon("next"), key, title, source, dep(c), ver(c),
            title, desc, body, caution, tech))
    out.append('</div><details class="card"><summary>工程整合方式與架構圖</summary>'
               '<p>團隊工具由 Slack 訊息、GitLab 事件或排程觸發。Hermes 負責協調，Claude Code 與 Codex 負責不同的分析工作。</p>'
               '<div class="quick"><a href="L1.agent-runtime.html">Hermes 與模型分工 →</a>'
               '<a href="L2.qa-ticket-lifecycle.html">工單生命週期 →</a></div>'
               '<p>獨立執行器從命令列讀取任務檔（request），由執行環境（env）限制可用工具，'
               '呼叫營建核心（CDC）後輸出回執（receipt）。下方流程圖說明如何傳入外部抽取的資料。</p>'
               '<div class="quick"><a href="L2.runtime-input.html">外部資料輸入 →</a>'
               '<a href="L3.air-run-lifecycle.html">執行與續跑 →</a><a href="#runner">驗證結果與產品缺口 →</a></div></details>')
    return ''.join(out)


def landing(A, nav, panels):
    meta = A.arch["meta"]
    brand = ('<header><div><a class="brand" href="#guide">%s</a>'
             '<h1>Engineering Lab</h1></div><nav>%s</nav></header>' %
             (WORDMARK, ''.join('<a href="%s">%s</a>' % (url, esc("全部缺口" if url == "gaps.html" else title)) for url, title in nav[1:])))
    bar = ('<div class="bar"><div class="tabs">%s</div>'
           '<span class="meta">v%s　·　Evidence cutoff %s</span></div>' %
           (''.join('<a data-page="%s" href="#%s">%s</a>' % (key, key, title) for key, title, _ in panels),
            esc(meta["architecture_version"]), esc(meta["evidence_cutoff"])))
    sections = ''.join('<section id="tab-%s" aria-label="%s">%s</section>' % (key, title, content)
                       for key, title, content in panels)
    return brand + '<main>' + bar + sections + '</main>' + SCRIPT


SCRIPT = """<script>
(function(){
  const pages = [...document.querySelectorAll('[data-page]')];
  const tasks = [...document.querySelectorAll('[data-task]')];
  const mobile = matchMedia('(max-width: 760px)');
  function select(link, active, target) {
    link.setAttribute('aria-current', active ? 'location' : 'false');
    document.getElementById(target).hidden = !active;
  }
  function navigate(moved) {
    const hash = location.hash.slice(1);
    const page = pages.some(a => a.dataset.page === hash) ? hash : 'guide';
    const task = tasks.find(a => a.dataset.task === hash) || (mobile.matches ? null : tasks[0]);
    pages.forEach(a => select(a, a.dataset.page === page, 'tab-' + a.dataset.page));
    tasks.forEach(a => {
      select(a, a === task, 'task-' + a.dataset.task);
      a.setAttribute('aria-expanded', String(a === task));
    });
    if (moved || (task && hash === task.dataset.task)) {
      if (task && hash === task.dataset.task) {
        if (mobile.matches) task.scrollIntoView();
        else document.querySelector('.workspace').scrollIntoView({block: 'nearest'});
      } else window.scrollTo(0, 0);
    }
  }
  window.addEventListener('hashchange', () => navigate(true));
  mobile.addEventListener('change', () => navigate(false));
  tasks.forEach(a => a.addEventListener('click', event => {
    if (mobile.matches && a.getAttribute('aria-current') === 'location') {
      event.preventDefault();
      history.replaceState(null, '', '#guide');
      navigate(false);
      a.scrollIntoView({block:'nearest'});
    }
  }));
  navigate(false);
  document.querySelectorAll('.copy').forEach(btn => {
    btn.addEventListener('click', async () => {
      const code = btn.parentElement.querySelector('code');
      const label = btn.querySelector('span');
      try {
        await navigator.clipboard.writeText(code.textContent);
        label.textContent = '已複製';
      } catch (_) {
        const range = document.createRange();
        range.selectNodeContents(code);
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        label.textContent = '請手動複製';
      }
      setTimeout(() => label.textContent = '複製', 2400);
    });
  });
})();
</script>"""

STYLE = """
body{--ink:#f3f6ff;--sub:#a8b7cd;--edge:#29384e;--accent:#5eead4;--surface:#101b2d;
 background:#09111f;color:var(--ink);font-size:15px;line-height:1.65}
header,main{max-width:1180px;padding:0 30px;margin:auto}
header,header>div,.brand,.bar,.tabs,.task,.phases,.copy{display:flex;align-items:center}
header,.bar{justify-content:space-between;gap:14px}
header{min-height:76px;border:0}
.brand svg{display:block;width:116px;height:auto}
h1{margin:0 0 0 18px;border-left:1px solid var(--edge);padding-left:18px;font:550 17px/1.4 system-ui,sans-serif;color:#c5d1e3}
nav{position:static;background:none;border:none;padding:0;gap:20px}
nav a{border:none;padding:0;font-size:13px;color:var(--sub)}
a{color:var(--accent);text-decoration:none}a:hover,nav a:hover{color:white}
:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.bar{border-bottom:1px solid var(--edge)}
.tabs{gap:32px}
.tabs a{font-weight:600;padding:12px 0;color:var(--sub);border-bottom:3px solid transparent}
.tabs a[aria-current=location]{color:var(--accent);border-color:currentColor}
.tabs a:hover{color:white}
section{padding:0;margin:24px 0 60px;overflow-wrap:anywhere}
.intro{display:grid;grid-template-columns:1fr 1fr;gap:38px;align-items:center;border:1px solid #294357;
 border-radius:18px;padding:28px 32px;background:linear-gradient(106deg,#112338 35%,transparent 90%),
 radial-gradient(#2a495b 0.8px,transparent 1px) 0 0/14px 14px,#0e2232}
.intro h2{font:650 clamp(30px,3.3vw,42px)/1.15 system-ui;letter-spacing:-1.4px}
.intro p{margin:10px 0 0;color:#c3d2e4}
.phases{justify-content:space-between;text-align:center}
.phases>div{flex:1;position:relative;min-width:0}
.phases>div+div:before{content:"";position:absolute;top:25px;left:0;transform:translateX(-50%);width:calc(100% - 72px);border-top:1px dashed #4a667b}
.phases i{display:grid;place-items:center;width:50px;height:50px;margin:0 auto 9px;
 border-radius:16px;color:var(--accent);border:1px solid #336c72;background:#113636}
.phases>div:nth-child(2) i{background:#132f52;color:#89c1ff;border-color:#365986}
.phases>div:last-child i{background:#242443;color:#c4b5fd;border:1px dashed #7c6ca1}
.phases svg{width:26px}
.phases span{font-size:13px;color:#bccde1}.phases b{display:block;font-size:17px;color:white}
.workspace{margin:28px 0;display:grid;grid-template-columns:30% minmax(0,1fr);column-gap:34px;
 grid-template-rows:repeat(9,auto) 1fr;align-items:start;scroll-margin:24px}
.workspace>h2,.workspace>h3,.task{grid-column:1}
.workspace h2{font-size:22px;letter-spacing:.02em;margin:0}
.workspace>h3{margin:18px 0 7px;color:var(--sub);font-size:13px;letter-spacing:.08em}
.task{gap:14px;padding:12px 15px;border:1px solid transparent;border-radius:12px;
 font-size:16px;font-weight:600;color:#dbe7f6;scroll-margin-top:10px}
.task small{display:block;font-size:12px;font-weight:400;color:var(--sub)}
.task svg{width:21px;color:var(--sub)}.task svg:last-child{margin-left:auto;width:16px}
.task:hover{background:#122239}
.task[aria-current=location]{border-color:#31736f;background:#103031;color:#94f6e0}
.task[aria-current=location] svg{color:var(--accent)}
article{grid-column:2;grid-row:1/-1;background:var(--surface);border:1px solid var(--edge);border-radius:18px;
 padding:26px 32px;min-width:0}
.overline{color:var(--accent);font-size:13px;font-weight:500;letter-spacing:.04em;margin-bottom:6px}
.workspace article h2{font-size:25px}
article p{color:#becde0;margin:4px 0 0}
article ol{list-style:none;counter-reset:step;padding:0;margin:24px 0}
article li{position:relative;padding:0 0 21px 43px;counter-increment:step}
article li:last-child{padding-bottom:0}
article li:before{content:counter(step);position:absolute;left:0;top:0;display:grid;place-items:center;
 width:28px;height:28px;background:#1d324a;color:#bbe0ff;border-radius:50%;font:600 14px system-ui}
article li:not(:last-child):after{content:"";position:absolute;top:33px;left:14px;bottom:5px;border-left:1px solid #334860}
article li b{font-size:16px}
article li p,article details p,article details a,.result,.caution,.prereq{font-size:14px}
.snippet{display:flex;align-items:center;gap:10px;justify-content:space-between;background:#080f1c;
 border:1px solid var(--edge);border-radius:9px;padding:11px 14px;margin:10px 0}
pre{white-space:pre-wrap;margin:0}
code{font:13px/1.7 ui-monospace,Menlo,monospace;color:#a7f3e3}
.copy{flex:none;gap:6px;padding:6px 10px;font:inherit;font-size:13px;border:1px solid #364861;
 border-radius:7px;color:#d4e1f1;background:#18273a;cursor:pointer}
.copy svg{width:15px}.copy:hover{border-color:var(--accent)}
.prereq,.result{color:var(--sub);margin-top:10px}
.demo{margin:20px 0}
.caution{border-left:3px solid #e6b35b;background:#27262a;color:#efdbb5;padding:10px 14px;border-radius:0 6px 6px 0;margin:18px 0}
.technical{border-top:1px solid var(--edge);padding-top:12px;margin-top:20px}
.technical summary{color:#c2ddff;font-size:14px}.technical p{margin-bottom:10px}
.card,.gl,.stk,.pan{background:var(--surface);border-color:var(--edge)}
.meter{gap:10px;display:grid;grid-template-columns:repeat(4,1fr);margin:20px 0 4px}
.meter div{background:#0a1422;border-radius:10px;padding:14px}
.meter b{margin-bottom:5px}
.gl{padding:14px}.gl .s,.b .s,.muted,.ly>.cap,.stkn,.hint,.it .s,.pan h3{color:var(--sub);font-size:13px}
.domain{--c:#72aaff}.agent{--c:#4bdcb0}
.quick{display:flex;flex-wrap:wrap;gap:8px 20px;margin:12px 0;font-size:14px}
@media(max-width:940px){
 header{flex-wrap:wrap;gap:8px;padding-block:14px}nav{gap:12px}
 .intro{gap:14px;padding:22px}.workspace{column-gap:20px;grid-template-columns:33% minmax(0,1fr)}
 article{padding:20px}.task{padding:10px;gap:9px;font-size:15px}
}
@media(max-width:760px){
 header,main{padding-inline:16px}header{display:block;padding-top:18px;padding-bottom:6px}
 .brand svg{width:104px}h1{font-size:15px;margin-left:12px;padding-left:12px}
 nav{margin-top:14px;gap:6px 14px}nav a{font-size:12px}
 .bar{flex-direction:column-reverse;align-items:stretch;gap:2px;padding-top:9px}
 .bar .meta{font-size:12px}.tabs{gap:4px;justify-content:space-between}
 section{margin-top:16px}.intro{grid-template-columns:1fr;padding:18px;gap:20px}.intro p{font-size:14px}
 .phases span{font-size:12px}.phases b{font-size:15px}.phases i{width:40px;height:40px;border-radius:12px}
 .phases svg{width:21px}.phases>div+div:before{top:20px;width:calc(100% - 52px)}
 .workspace{display:block;margin-top:22px}.workspace>h3{margin-top:12px}
 .task{padding:12px;gap:12px}.task[aria-current=location] svg:last-child{transform:rotate(90deg)}
 article{margin:6px 0 10px;padding:16px;border-radius:12px}.workspace article h2{font-size:21px}
 article li{padding-left:36px}.overline{font-size:12px}.demo .snippet{flex-direction:column;align-items:start}
 .snippet{padding:9px;flex-wrap:wrap}.meter{grid-template-columns:1fr 1fr}.two{grid-template-columns:1fr}
 .stk,.pan{padding:12px 10px}.ly{padding:10px 8px}.bx,.cards{grid-template-columns:1fr}
 .tabs a{font-size:clamp(12px,3.5vw,14px)}
}
"""
