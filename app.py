"""
EasyQL Web Interface
Run: python3 app.py
Open: http://localhost:5000
"""

import sys
import os
from pathlib import Path
from flask import Flask, request, jsonify, render_template_string

sys.path.insert(0, str(Path(__file__).parent))

from parser import parse_core
from engine import Engine
from static_check import static_check
from errors import SemanticError
from lark.exceptions import UnexpectedInput

app = Flask(__name__)

# Persistent dataset store (server-side source of truth)
ENV_STORE = {
    "oyutnuud": [
        {"ner": "Bat",   "nas": 21},
        {"ner": "Bold",  "nas": 19},
        {"ner": "Saraa", "nas": 25},
    ]
}

HTML = """
<!DOCTYPE html>
<html lang="mn">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>EasyQL — Монгол Өгөгдлийн Хэл</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: 'Segoe UI', system-ui, sans-serif;
    background: #0f1117;
    color: #e2e8f0;
    height: 100vh;
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }

  header {
    background: #1a1d2e;
    border-bottom: 1px solid #2d3148;
    padding: 12px 24px;
    display: flex;
    align-items: center;
    gap: 12px;
    flex-shrink: 0;
  }
  header h1 { font-size: 1.15rem; font-weight: 800; color: #a78bfa; letter-spacing: -.01em; }
  header .sub { font-size: 0.78rem; color: #475569; }

  .workspace { flex: 1; display: flex; overflow: hidden; }

  /* ── columns ── */
  .left-col {
    display: flex; flex-direction: column; overflow: hidden;
    min-width: 200px; width: 50%;
  }
  .right-col {
    display: flex; flex-direction: column; overflow: hidden;
    flex: 1; min-width: 200px;
  }

  /* ── drag handles ── */
  .drag-h {
    width: 5px; background: #1e2235; cursor: col-resize;
    flex-shrink: 0; transition: background .15s;
  }
  .drag-h:hover, .drag-h.active { background: #7c3aed; }
  .drag-v {
    height: 5px; background: #1e2235; cursor: row-resize;
    flex-shrink: 0; transition: background .15s;
  }
  .drag-v:hover, .drag-v.active { background: #7c3aed; }

  /* ── panels ── */
  .panel { display: flex; flex-direction: column; overflow: hidden; min-height: 60px; }
  .panel-header {
    background: #151827; padding: 8px 14px;
    font-size: 0.68rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: .09em; color: #475569;
    border-bottom: 1px solid #1e2235;
    display: flex; justify-content: space-between; align-items: center;
    flex-shrink: 0; user-select: none;
  }

  textarea {
    flex: 1; background: #0d1017; color: #e2e8f0;
    border: none; outline: none; padding: 14px 16px;
    font-family: 'JetBrains Mono','Fira Code','Cascadia Code','Consolas',monospace;
    font-size: 0.92rem; line-height: 1.65; resize: none; min-height: 0;
  }
  textarea::placeholder { color: #263045; }

  .output-body {
    flex: 1; padding: 14px 16px;
    font-family: 'JetBrains Mono','Fira Code',monospace;
    font-size: 0.85rem; line-height: 1.7;
    overflow-y: auto; white-space: pre-wrap;
    background: #090c12; min-height: 0;
  }

  .out-ok    { color: #34d399; }
  .out-error { color: #f87171; }
  .out-info  { color: #475569; }

  /* ── buttons ── */
  .run-btn {
    background: #7c3aed; color: #fff; border: none; border-radius: 5px;
    padding: 5px 16px; font-size: 0.74rem; font-weight: 700;
    cursor: pointer; transition: background .15s;
  }
  .run-btn:hover { background: #6d28d9; }

  .tag {
    background: #1e293b; color: #64748b; border-radius: 4px;
    padding: 2px 8px; font-size: 0.68rem; font-weight: 600;
  }
  .hint-bar {
    padding: 5px 14px; font-size: 0.68rem; color: #2d3f55;
    border-top: 1px solid #1e2235; font-family: monospace;
    flex-shrink: 0; user-select: none;
  }

  /* ── dataset builder ── */
  .ds-builder {
    flex: 1; overflow-y: auto; background: #0d1017;
    display: flex; flex-direction: column; gap: 0; min-height: 0;
  }

  .ds-form {
    padding: 12px 14px; border-bottom: 1px solid #1e2235;
    display: flex; flex-direction: column; gap: 8px;
  }

  .ds-form label {
    font-size: 0.68rem; color: #475569; font-weight: 600;
    text-transform: uppercase; letter-spacing: .06em;
  }

  .ds-input {
    background: #13172a; border: 1px solid #2d3148; border-radius: 5px;
    color: #e2e8f0; padding: 6px 10px; font-size: 0.84rem;
    font-family: 'JetBrains Mono', monospace; outline: none; width: 100%;
    transition: border-color .15s;
  }
  .ds-input:focus { border-color: #7c3aed; }
  .ds-input::placeholder { color: #2d3f55; }

  .ds-row { display: flex; gap: 6px; align-items: center; }
  .ds-row .ds-input { flex: 1; }

  .icon-btn {
    background: #1e2235; border: 1px solid #2d3148; color: #94a3b8;
    border-radius: 5px; padding: 5px 10px; cursor: pointer;
    font-size: 0.78rem; white-space: nowrap; transition: all .15s;
    flex-shrink: 0;
  }
  .icon-btn:hover { background: #2d3148; color: #e2e8f0; }

  .save-btn {
    background: #0f766e; color: #fff; border: none; border-radius: 5px;
    padding: 7px 0; font-size: 0.78rem; font-weight: 700;
    cursor: pointer; transition: background .15s; width: 100%;
  }
  .save-btn:hover { background: #0d6460; }

  /* rows table */
  .rows-wrap { overflow-x: auto; }
  #rows-table {
    width: 100%; border-collapse: collapse;
    font-size: 0.78rem; font-family: 'JetBrains Mono', monospace;
  }
  #rows-table th {
    background: #151827; color: #475569; padding: 5px 8px;
    font-size: 0.65rem; text-transform: uppercase; letter-spacing: .07em;
    border-bottom: 1px solid #1e2235; white-space: nowrap;
  }
  #rows-table td { padding: 3px 4px; border-bottom: 1px solid #13172a; }
  #rows-table input {
    background: transparent; border: none; outline: none;
    color: #e2e8f0; width: 100%; padding: 3px 4px;
    font-size: 0.78rem; font-family: inherit;
  }
  #rows-table input:focus { background: #1a1f35; border-radius: 3px; }
  #rows-table .del-row {
    background: none; border: none; color: #475569; cursor: pointer;
    font-size: 0.8rem; padding: 2px 6px;
  }
  #rows-table .del-row:hover { color: #f87171; }

  /* saved datasets list */
  .ds-list { padding: 10px 14px; display: flex; flex-direction: column; gap: 6px; }
  .ds-chip {
    background: #151827; border: 1px solid #1e2235; border-radius: 6px;
    padding: 6px 10px; display: flex; justify-content: space-between; align-items: center;
  }
  .ds-chip-name { font-size: 0.8rem; font-family: monospace; color: #a78bfa; font-weight: 600; }
  .ds-chip-info { font-size: 0.68rem; color: #475569; }
  .ds-chip-del {
    background: none; border: none; color: #334155; cursor: pointer;
    font-size: 0.78rem; padding: 2px 6px;
  }
  .ds-chip-del:hover { color: #f87171; }

  /* result table */
  table.res { border-collapse: collapse; margin-top: 4px; }
  table.res th, table.res td { border: 1px solid #1e2235; padding: 4px 12px; text-align: left; font-size: 0.8rem; }
  table.res th { background: #13172a; color: #a78bfa; }
  table.res td { color: #cbd5e1; }
  .preview-cell-text { color: #cbd5e1; padding: 2px 4px; font-size: .8rem; }

  body.dragging   { user-select: none; cursor: col-resize; }
  body.dragging-v { user-select: none; cursor: row-resize; }
</style>
</head>
<body>

<header>
  <h1>⬡ EasyQL</h1>
  <span class="sub">Монгол Өгөгдлийн Pipeline Хэл</span>
</header>

<div class="workspace">

  <!-- ════ LEFT ════ -->
  <div class="left-col" id="leftCol">

    <!-- Code editor -->
    <div class="panel" id="codePanel" style="flex:6;">
      <div class="panel-header">
        <span>📝 Код бичих</span>
        <button class="run-btn" onclick="runCode()">▶ Ажиллуулах &nbsp;<kbd style="font-size:.65rem;opacity:.7;">⌘↵</kbd></button>
      </div>
      <textarea id="code-area" spellcheck="false" placeholder="-- Код бичнэ үү
jagsaalt(
  bichleg(ner: Bat, nas: 21),
  bichleg(ner: Bold, nas: 19)
) |> shuuh(nas > 20) |> songoh(ner)

-- эсвэл нэмсэн dataset нэрийг ашиглана:
-- minii_data |> shuuh(nas > 18)"></textarea>
      <div class="hint-bar">shuuh(нөхцөл) &nbsp;·&nbsp; songoh(талбар,...) &nbsp;·&nbsp; huvirgah(илэрхийлэл)</div>
    </div>

    <div class="drag-v" id="dragV"></div>

    <!-- Dataset builder -->
    <div class="panel" id="dsPanel" style="flex:4;">
      <div class="panel-header">
        <span>🗄 Dataset нэмэх</span>
        <span id="ds-status" style="font-size:.68rem;color:#34d399;"></span>
      </div>
      <div class="ds-builder">

        <!-- Step 1: name + columns -->
        <div class="ds-form">
          <div>
            <label>Dataset нэр</label>
            <input id="ds-name" class="ds-input" placeholder="жш: minii_data" style="margin-top:4px;">
          </div>
          <div>
            <label>Баганын нэрс (таслалаар тусгаарла)</label>
            <div class="ds-row" style="margin-top:4px;">
              <input id="ds-cols" class="ds-input" placeholder="жш: ner, nas, turul">
              <button class="icon-btn" onclick="buildTable()">↵ Хүснэгт үүсгэх</button>
            </div>
          </div>
        </div>

        <!-- Step 2: row input table -->
        <div id="table-section" style="display:none; padding: 0 14px 8px;">
          <div class="rows-wrap">
            <table id="rows-table">
              <thead id="rows-head"></thead>
              <tbody id="rows-body"></tbody>
            </table>
          </div>
          <div style="display:flex; gap:6px; margin-top:8px;">
            <button class="icon-btn" onclick="addRow()" style="flex:1;">+ Мөр нэмэх</button>
            <button class="save-btn" onclick="saveDataset()" style="flex:2;">✓ Хадгалах &amp; Дуусгах</button>
          </div>
        </div>

        <!-- Saved list -->
        <div id="ds-list" class="ds-list"></div>
      </div>
    </div>
  </div>

  <div class="drag-h" id="dragH"></div>

  <!-- ════ RIGHT ════ -->
  <div class="right-col" id="rightCol">

    <!-- Output -->
    <div class="panel" id="outPanel" style="flex:5;">
      <div class="panel-header">
        <span>📤 Үр дүн</span>
        <span id="status-tag" class="tag">—</span>
      </div>
      <div class="output-body" id="output">
        <span class="out-info">Код бичээд ▶ Ажиллуулах дарна уу.</span>
      </div>
    </div>

    <div class="drag-v" id="dragV2"></div>

    <!-- Dataset preview -->
    <div class="panel" id="dsPreviewPanel" style="flex:5;">
      <div class="panel-header"><span>👁 Dataset харах</span></div>
      <div class="output-body" id="ds-preview">
        <span class="out-info">Dataset нэмсний дараа энд харагдана.</span>
      </div>
    </div>
  </div>
</div>

<script>
/* ═══════ DRAG ═══════ */
(function(){
  const handle = document.getElementById('dragH');
  const leftCol = document.getElementById('leftCol');
  const ws = document.querySelector('.workspace');
  let drag=false, sx, sw;
  handle.addEventListener('mousedown', e => {
    drag=true; sx=e.clientX; sw=leftCol.getBoundingClientRect().width;
    handle.classList.add('active'); document.body.classList.add('dragging'); e.preventDefault();
  });
  document.addEventListener('mousemove', e => {
    if(!drag) return;
    const total = ws.getBoundingClientRect().width;
    leftCol.style.width = Math.min(Math.max(sw+(e.clientX-sx),200),total-200)+'px';
    leftCol.style.flex = 'none';
  });
  document.addEventListener('mouseup', () => { drag=false; handle.classList.remove('active'); document.body.classList.remove('dragging'); });
})();

function makeVDrag(hid, topId, botId){
  const h=document.getElementById(hid), top=document.getElementById(topId), bot=document.getElementById(botId);
  let drag=false, sy, th, bh;
  h.addEventListener('mousedown', e => {
    drag=true; sy=e.clientY; th=top.getBoundingClientRect().height; bh=bot.getBoundingClientRect().height;
    h.classList.add('active'); document.body.classList.add('dragging-v'); e.preventDefault();
  });
  document.addEventListener('mousemove', e => {
    if(!drag) return;
    const dy=e.clientY-sy;
    top.style.flex='none'; bot.style.flex='none';
    top.style.height=Math.max(60,th+dy)+'px'; bot.style.height=Math.max(60,bh-dy)+'px';
  });
  document.addEventListener('mouseup', () => { if(!drag)return; drag=false; h.classList.remove('active'); document.body.classList.remove('dragging-v'); });
}
makeVDrag('dragV','codePanel','dsPanel');
makeVDrag('dragV2','outPanel','dsPreviewPanel');

/* ═══════ DATASET BUILDER ═══════ */
let extraDatasets = {};
let serverDatasets = {
  oyutnuud: [{ner:'Bat',nas:21},{ner:'Bold',nas:19},{ner:'Saraa',nas:25}],
};
let currentCols = [];

function buildTable(){
  const name = document.getElementById('ds-name').value.trim();
  const colsRaw = document.getElementById('ds-cols').value.trim();
  if(!name){ flashStatus('Dataset нэр оруулна уу', '#f87171'); return; }
  if(!colsRaw){ flashStatus('Баганын нэр оруулна уу', '#f87171'); return; }

  currentCols = colsRaw.split(',').map(s => s.trim()).filter(Boolean);
  if(!currentCols.length){ flashStatus('Дор хаяж нэг багана байх ёстой', '#f87171'); return; }

  const head = document.getElementById('rows-head');
  head.innerHTML = '<tr>'
    + currentCols.map(c => `<th>${esc(c)}</th>`).join('')
    + '<th style="width:30px;"></th>'
    + '</tr>';

  document.getElementById('rows-body').innerHTML = '';
  document.getElementById('table-section').style.display = 'block';
  addRow();
  flashStatus('', '');
}

function addRow(){
  const tbody = document.getElementById('rows-body');
  const tr = document.createElement('tr');
  tr.innerHTML = currentCols.map(c =>
    `<td><input placeholder="${esc(c)}" data-col="${c}" oninput="liveSync()" onkeydown="rowKeydown(event,this)"></td>`
  ).join('') + `<td><button class="del-row" onclick="this.closest('tr').remove(); liveSync()">✕</button></td>`;
  tbody.appendChild(tr);
  tr.querySelector('input').focus();
}

function rowKeydown(e, el){
  if(e.key === 'Enter'){
    e.preventDefault();
    const inputs = [...el.closest('tr').querySelectorAll('input')];
    const idx = inputs.indexOf(el);
    if(idx < inputs.length - 1) inputs[idx+1].focus();
    else addRow();
  }
}

let autoRunTimer = null;

// reads column names straight from the rendered <th> cells — never stale
function liveSync(){
  const name = document.getElementById('ds-name').value.trim();
  if(!name) return;

  // get column names from the actual header cells
  const headers = [...document.querySelectorAll('#rows-head th')]
    .map(th => th.textContent.trim())
    .filter(Boolean);
  if(!headers.length) return;

  const rows = [];
  document.querySelectorAll('#rows-body tr').forEach(tr => {
    const inputs = [...tr.querySelectorAll('input')];
    const record = {};
    let hasValue = false;
    inputs.forEach((inp, i) => {
      if(i >= headers.length) return;
      const val = inp.value.trim();
      if(val !== '') hasValue = true;
      record[headers[i]] = (val !== '' && !isNaN(val)) ? Number(val) : val;
    });
    if(hasValue) rows.push(record);
  });

  if(rows.length){
    extraDatasets[name] = rows;
    renderDsPreview();   // updates bottom-right table immediately
    renderDsList();
    flashStatus(`↺ "${name}" шинэчлэгдсэн`, '#94a3b8');
  }

  // re-run code 600ms after you stop typing
  const code = document.getElementById('code-area').value.trim();
  if(code){
    clearTimeout(autoRunTimer);
    autoRunTimer = setTimeout(() => runCode(true), 600);
  }
}

function saveDataset(){
  const name = document.getElementById('ds-name').value.trim();
  if(!name){ flashStatus('Dataset нэр оруулна уу', '#f87171'); return; }
  if(!currentCols.length){ flashStatus('Эхлээд хүснэгт үүсгэнэ үү', '#f87171'); return; }

  liveSync();  // final sync before confirming

  const saved = extraDatasets[name];
  if(!saved || !saved.length){ flashStatus('Дор хаяж нэг мөр оруулна уу', '#f87171'); return; }

  flashStatus(`✓ "${name}" хадгалагдлаа`, '#34d399');
}

function removeDataset(name){
  delete extraDatasets[name];
  renderDsPreview();
  renderDsList();
}

function flashStatus(msg, color){
  const el = document.getElementById('ds-status');
  el.style.color = color;
  el.textContent = msg;
  if(msg) setTimeout(()=>{ el.textContent=''; }, 3000);
}

function renderDsList(){
  const div = document.getElementById('ds-list');
  const all = Object.entries(extraDatasets);
  if(!all.length){ div.innerHTML=''; return; }
  div.innerHTML = all.map(([name,rows]) =>
    `<div class="ds-chip">
      <span class="ds-chip-name">${esc(name)}</span>
      <span class="ds-chip-info">${rows.length} мөр · ${rows.length?Object.keys(rows[0]).join(', '):''}</span>
      <button class="ds-chip-del" onclick="removeDataset('${esc(name)}')">✕</button>
    </div>`
  ).join('');
}

function renderDsPreview(){
  const div = document.getElementById('ds-preview');
  const all = { ...serverDatasets, ...extraDatasets };
  let html = '';
  for(const [name,rows] of Object.entries(all)){
    html += `<div style="margin-bottom:18px;">
      <div style="color:#a78bfa;font-weight:700;margin-bottom:6px;font-family:monospace;font-size:.82rem;">${esc(name)}</div>`;
    if(!Array.isArray(rows)||!rows.length){ html+='<div class="out-info" style="font-size:.78rem;">хоосон</div></div>'; continue; }

    if(typeof rows[0] !== 'object' || rows[0] === null){
      html += '<table class="res"><tr><th>value</th></tr>';
      rows.forEach(v => { html += `<tr><td>${esc(String(v))}</td></tr>`; });
      html += '</table></div>';
      continue;
    }

    const keys = Object.keys(rows[0]);
    html += '<table class="res"><tr>'+keys.map(k=>`<th>${esc(k)}</th>`).join('')+'</tr>';
    rows.forEach(row => {
      html += '<tr>' + keys.map(k => `<td>${esc(String(row[k] ?? ''))}</td>`).join('') + '</tr>';
    });
    html += '</table></div>';
  }
  div.innerHTML = html || '<span class="out-info">Dataset байхгүй</span>';
}

/* ═══════ RUN ═══════ */
async function runCode(silent=false){
  const code = document.getElementById('code-area').value;
  const out  = document.getElementById('output');
  const tag  = document.getElementById('status-tag');
  if(!silent){ out.innerHTML='<span class="out-info">Ажиллаж байна...</span>'; }
  tag.textContent='...'; tag.style.color='';

  const res  = await fetch('/run',{
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({code, datasets: extraDatasets})
  });
  const data = await res.json();

  if(data.error){
    out.innerHTML=`<span class="out-error">${esc(data.error)}</span>`;
    tag.textContent='Алдаа'; tag.style.color='#f87171';
  } else {
    out.innerHTML = formatResult(data.result);
    tag.textContent='OK'; tag.style.color='#34d399';

    // refresh datasets from server (so update reflects in tables)
    if(data.datasets){
      serverDatasets = data.datasets;
      // sync extraDatasets so next run sends the updated values
      for(const k of Object.keys(extraDatasets)){
        if(k in data.datasets) extraDatasets[k] = data.datasets[k];
      }
      renderDsPreview();
      renderDsList();
    }
  }
}

function formatResult(r){
  if(Array.isArray(r)&&r.length&&typeof r[0]==='object'&&r[0]!==null){
    const keys=Object.keys(r[0]);
    let h='<table class="res"><tr>'+keys.map(k=>`<th>${esc(String(k))}</th>`).join('')+'</tr>';
    for(const row of r) h+='<tr>'+keys.map(k=>`<td>${esc(String(row[k]??''))}</td>`).join('')+'</tr>';
    return h+'</table>';
  }
  if(Array.isArray(r)) return '<span class="out-ok">['+r.map(v=>esc(String(v))).join(', ')+']</span>';
  return `<span class="out-ok">${esc(JSON.stringify(r,null,2))}</span>`;
}

function esc(s){ return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }

// init
renderDsPreview();

document.getElementById('code-area').addEventListener('keydown', e => {
  if((e.metaKey||e.ctrlKey)&&e.key==='Enter'){ e.preventDefault(); runCode(); }
});
// Enter on ds-name → focus cols
document.getElementById('ds-name').addEventListener('keydown', e => {
  if(e.key==='Enter') document.getElementById('ds-cols').focus();
});
// Enter on ds-cols → build table
document.getElementById('ds-cols').addEventListener('keydown', e => {
  if(e.key==='Enter') buildTable();
});
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/run", methods=["POST"])
def run():
    body  = request.get_json(force=True)
    code  = body.get("code", "").strip()
    extra = body.get("datasets", {})

    if not code:
        return jsonify({"error": "Код хоосон байна"})

    global ENV_STORE

    # Merge client-side datasets into server store before running
    if isinstance(extra, dict):
        for k, v in extra.items():
            ENV_STORE[k] = v

    try:
        ast    = parse_core(code)
        static_check(ast)
        result = Engine().eval(ast, ENV_STORE)
        return jsonify({"result": result, "datasets": ENV_STORE})
    except SemanticError as e:
        return jsonify({"error": str(e)})
    except UnexpectedInput as e:
        return jsonify({"error": f"[Syntax алдаа] {e}"})
    except Exception as e:
        return jsonify({"error": f"[Алдаа] {e}"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    print(f"🚀  http://localhost:{port}  дээр нээнэ үү")
    # macOS дээр watchdog/fsevents reloader алдаа гарч болох тул reloader-г унтраав.
    app.run(debug=True, use_reloader=False, port=port)
