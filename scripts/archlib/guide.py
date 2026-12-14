"""Task-oriented front page. Availability and evidence come from the architecture model."""
from .render import esc

# SVG line icons share a 24-unit grid. They identify tasks, never verification status.
ICONS = {
    "brand": "M2 5h20L12 21z M6 11h12 M9 16h6",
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
    command = ("cd ~/agent-runner-lab &&\n"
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
    brand = ('<header><div><a class="brand" href="#guide">%s EagleAI</a>'
             '<h1>Mac mini 研發進度</h1></div><nav>%s</nav></header>' %
             (icon("brand"), ''.join('<a href="%s">%s</a>' % (url, esc("全部缺口" if url == "gaps.html" else title)) for url, title in nav[1:])))
    bar = ('<div class="bar"><div class="tabs">%s</div>'
           '<span class="meta">v%s　·　證據截止 %s</span></div>' %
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
.brand{gap:9px;font:bold 21px system-ui;letter-spacing:-.6px;color:white}
.brand svg{color:var(--accent);width:29px;stroke-width:2.5}
h1{margin:0 0 0 18px;border-left:1px solid var(--edge);padding-left:18px;font-weight:500;font-size:15px;color:#c5d1e3}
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
