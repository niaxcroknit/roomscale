"""v1.1: 자주 쓰는 크기, 박스 안 물건 적기·찾기, 그림으로 저장·공유. web-source/room-planner.html을 고쳐요."""
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)

# ================= CSS =================
rep(".toast{", """/* v1.1 */
header .hdr{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.findbtn{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--line);background:var(--sheet);color:var(--ink);font:500 13px var(--sans);padding:7px 12px;border-radius:8px;cursor:pointer;min-height:36px}
.findbtn:hover{background:var(--hover)}
.findbtn svg,.hbtn svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;vertical-align:-3px}
.stage.cmp #sharebtn{display:none}
select.preset{font:14px var(--sans);color:var(--ink);background:var(--paper);border:1px dashed var(--line);border-radius:6px;padding:7px 8px;width:100%;min-width:0}
textarea{font:14px/1.5 var(--sans);color:var(--ink);background:var(--paper);border:1px solid var(--rule);border-radius:6px;padding:7px 9px;width:100%;min-width:0;resize:vertical}
textarea:focus-visible,select:focus-visible{outline:2px solid var(--line);outline-offset:1px}
.boxrow .nm small{display:block;font-size:11.5px;color:var(--ink-2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.find-in{display:flex;gap:8px;align-items:center;background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:4px 10px}
.find-in svg{width:18px;height:18px;flex:none;fill:none;stroke:var(--ink-2);stroke-width:2;stroke-linecap:round}
.find-in input{border:0;background:none;font:16px var(--sans);padding:8px 0}
.find-in input:focus-visible{outline:none}
.fres{display:flex;flex-direction:column;gap:6px;margin:0;padding:0;list-style:none;overflow-y:auto;min-height:0;flex:1 1 auto}
.fres button{width:100%;text-align:left;border:1px solid var(--rule);background:var(--sheet);border-radius:10px;padding:10px 12px;cursor:pointer;display:flex;flex-direction:column;gap:3px;color:var(--ink);font-family:var(--sans)}
.fres button:hover{background:var(--hover);border-color:var(--line)}
.fres .what{font-size:15px;font-weight:500}
.fres .where{font-size:12.5px;color:var(--ink-2)}
.fres mark{background:var(--shade-3);color:var(--ink);border-radius:3px;padding:0 2px}
.box.hit rect{stroke:var(--ink);stroke-dasharray:none}
#cv .box.hit rect{stroke-width:3px}
.toast{""")
rep(".stage.cmp .zoom,", ".stage.cmp .zoom,.stage.cmp #sharebtn,")

# ================= markup =================
rep('''    <h1>룸 스케일<small>단위 cm</small></h1>
    <nav class="tabs" aria-label="보기 전환">''', '''    <h1>룸 스케일<small>단위 cm</small></h1>
    <div class="hdr"><button class="findbtn" type="button" data-act="find-open" aria-label="박스 속 물건 찾기"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>물건 찾기</button>
    <nav class="tabs" aria-label="보기 전환">''')
rep('''      <button id="tab-inner" type="button" data-act="view-inner">가구 속 정리</button>
    </nav>''', '''      <button id="tab-inner" type="button" data-act="view-inner">가구 속 정리</button>
    </nav></div>''')
rep('''<span class="hist"><button class="hbtn" id="helpbtn"''', '''<span class="hist"><button class="hbtn" id="sharebtn" data-act="share-img" title="지금 그림을 이미지로 저장하거나 보내기" aria-label="그림으로 저장·공유"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3M7 8l5-5 5 5"/><path d="M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/></svg><span> 그림 저장</span></button><button class="hbtn" id="helpbtn"''')
rep('<div class="mgr-back" id="mgr" hidden></div>', '<div class="mgr-back" id="mgr" hidden></div>\n<div class="mgr-back" id="find" hidden></div>')

# ================= presets =================
rep("let newShape = 'rect', sideX = 0;", """let newShape = 'rect', sideX = 0, nfPreset = '', nbPreset = '', findOpen = false, findQ = '', foundBox = null;
// ---------- 자주 쓰는 크기 (cm) ----------
// 가구: [이름, 가로, 깊이, 높이, 칼락스처럼 정사각 칸이면 [열, 행]]
const FURN_PRESETS = [
  ['침대 (매트리스 크기 · 높이는 대략)', [['싱글 침대', 100, 200, 40], ['슈퍼싱글 침대', 110, 200, 40], ['더블 침대', 140, 200, 40], ['퀸 침대', 150, 200, 40], ['킹 침대', 160, 200, 40]]],
  ['이케아', [['칼락스 2×2', 77, 39, 77, [2, 2]], ['칼락스 1×4', 42, 39, 147, [1, 4]], ['칼락스 2×4', 77, 39, 147, [2, 4]], ['칼락스 4×4', 147, 39, 147, [4, 4]],
    ['팍스 옷장 100', 100, 58, 201], ['팍스 옷장 50', 50, 58, 201], ['말름 3칸 서랍장', 80, 48, 78], ['말름 6칸 서랍장', 160, 48, 78]]],
  ['흔한 크기 (대략)', [['책상 120', 120, 60, 73], ['책상 140', 140, 70, 73], ['3인 소파', 210, 90, 80]]],
];
// 수납함: [이름, 가로(앞면), 높이, 깊이]
const BOX_PRESETS = [
  ['이케아', [['삼라 11L', 39, 14, 28], ['삼라 22L', 39, 28, 28], ['드뢰나 (칼락스 칸 상자)', 33, 33, 38]]],
];
function myBoxSizes(){ // 내가 이미 넣어 본 수납함 크기 (모든 배치안)
  const seen = new Map();
  for (const q of STORE.plans) for (const f of q.furniture) for (const b of f.boxes){ const k = `${b.name}|${b.w}|${b.h}|${b.d}`; if (!seen.has(k)) seen.set(k, [b.name, b.w, b.h, b.d]) }
  return [...seen.values()].slice(0, 30);
}
function myFurnSizes(){
  const seen = new Map();
  for (const q of STORE.plans) for (const f of q.furniture){ const k = `${f.name}|${f.w}|${f.d}|${f.h}`; if (!seen.has(k) && (f.shape || 'rect') === 'rect') seen.set(k, [f.name, f.w, f.d, f.h]) }
  return [...seen.values()].slice(0, 30);
}
const furnPresetList = () => [...FURN_PRESETS, ...(myFurnSizes().length ? [['내가 넣어 본 가구', myFurnSizes()]] : [])];
const boxPresetList = () => [...(myBoxSizes().length ? [['내가 넣어 본 수납함', myBoxSizes()]] : []), ...BOX_PRESETS];
const findPreset = (list, key) => { for (const [g, items] of list) for (const it of items) if (g + '|' + it[0] === key) return it; return null };
const presetSelect = (id, list, key, fmt) => `<select id="${id}" class="preset" aria-label="자주 쓰는 크기에서 고르기"><option value="">자주 쓰는 크기에서 고르기…</option>${list.map(([g, items]) =>
  `<optgroup label="${esc(g)}">${items.map(it => `<option value="${esc(g + '|' + it[0])}" ${g + '|' + it[0] === key ? 'selected' : ''}>${esc(it[0])} · ${fmt(it)}</option>`).join('')}</optgroup>`).join('')}</select>`;
function kallaxLayout(cols, rows){ // 33cm 정사각 칸
  const col = () => stack(Array(rows - 1).fill(33));
  const build = n => n <= 1 ? col() : {split:'v', at:33, a:col(), b:build(n - 1)};
  return build(cols);
}""")

# furniture add card: preset select + prefilled fields
rep('''    h += `<section class="card"><h2>가구 추가</h2><label for="nf-name">이름<input id="nf-name" type="text" placeholder="예: 서랍장"></label>
      <div class="shapes">${['rect','L','tri'].map(k => `<button class="shape" data-act="nshape" data-s="${k}" aria-pressed="${newShape===k}">${shapeIco[k]}${shapeName[k]}</button>`).join('')}</div>
      <div class="grid3">${num('nf-w', newShape === 'L' ? 160 : newShape === 'tri' ? 40 : 80, '가로')}${num('nf-d', newShape === 'L' ? 140 : newShape === 'tri' ? 40 : 45, '깊이')}${num('nf-h', 100, '높이')}</div>''',
'''    const fpz = nfPreset && findPreset(furnPresetList(), nfPreset);
    h += `<section class="card"><h2>가구 추가</h2>${presetSelect('nf-preset', furnPresetList(), nfPreset, it => `${it[1]}×${it[2]}×${it[3]}`)}
      <label for="nf-name">이름<input id="nf-name" type="text" placeholder="예: 서랍장" value="${fpz ? esc(fpz[0]) : ''}"></label>
      <div class="shapes">${['rect','L','tri'].map(k => `<button class="shape" data-act="nshape" data-s="${k}" aria-pressed="${newShape===k}">${shapeIco[k]}${shapeName[k]}</button>`).join('')}</div>
      <div class="grid3">${num('nf-w', fpz ? fpz[1] : newShape === 'L' ? 160 : newShape === 'tri' ? 40 : 80, '가로')}${num('nf-d', fpz ? fpz[2] : newShape === 'L' ? 140 : newShape === 'tri' ? 40 : 45, '깊이')}${num('nf-h', fpz ? fpz[3] : 100, '높이')}</div>
      ${fpz && fpz[4] ? `<p class="note">칸 ${fpz[4][0] * fpz[4][1]}개(한 칸 33×33)까지 나눠서 넣어요.</p>` : ''}''')
rep('''      if (newShape === 'L'){ nf.t1 = val('nf-t1') || 60; nf.t2 = val('nf-t2') || 60 }''',
'''      if (newShape === 'L'){ nf.t1 = val('nf-t1') || 60; nf.t2 = val('nf-t2') || 60 }
      const pz = nfPreset && findPreset(furnPresetList(), nfPreset);
      if (pz && pz[4] && newShape === 'rect' && w === pz[1] && d === pz[2] && h === pz[3]){ // 칼락스: 33cm 칸으로 나눠 두기
        const [c, r] = pz[4]; nf.innerAuto = false; nf.inner = {w:r1(c * 33 + (c - 1) * T), h:r1(r * 33 + (r - 1) * T), d:d}; nf.layout = kallaxLayout(c, r) }
      nfPreset = '';''')
rep("    case 'nshape': newShape = t.dataset.s; break;", "    case 'nshape': newShape = t.dataset.s; if (newShape !== 'rect') nfPreset = ''; break;")

# box add card: preset select
rep('''    h += `<section class="card"><h2>수납함 넣기</h2><label for="nb-name">이름<input id="nb-name" type="text" placeholder="예: 리빙박스 M"></label>
      <div class="grid4">${num('nb-w', 30, '가로', .1)}${num('nb-h', 25, '높이', .1)}${num('nb-d', 35, '깊이', .1)}${num('nb-q', 1, '개수')}</div>''',
'''    const bpz = nbPreset && findPreset(boxPresetList(), nbPreset);
    h += `<section class="card"><h2>수납함 넣기</h2>${presetSelect('nb-preset', boxPresetList(), nbPreset, it => `${it[1]}×${it[2]}×${it[3]}`)}
      <label for="nb-name">이름<input id="nb-name" type="text" placeholder="예: 리빙박스 M" value="${bpz ? esc(bpz[0]) : ''}"></label>
      <div class="grid4">${num('nb-w', bpz ? bpz[1] : 30, '가로', .1)}${num('nb-h', bpz ? bpz[2] : 25, '높이', .1)}${num('nb-d', bpz ? bpz[3] : 35, '깊이', .1)}${num('nb-q', 1, '개수')}</div>''')

# preset change handlers (select fires change)
rep("panel.addEventListener('change', e => { if (['o-name',", """panel.addEventListener('change', e => {
  if (e.target.id === 'nf-preset'){ nfPreset = e.target.value; if (nfPreset) newShape = 'rect'; renderPanel(); return }
  if (e.target.id === 'nb-preset'){ nbPreset = e.target.value; renderPanel(); return }
});
panel.addEventListener('change', e => { if (['o-name',""")

# ================= box contents =================
rep('''        <label for="b-z">앞에서 안쪽으로 밀어 넣은 거리 (cm)<input id="b-z" type="number" inputmode="decimal" min="0" step=".1" value="${bx.z || 0}"></label>''',
'''        <label for="b-items">안에 든 것 <span style="font-weight:400">(쉼표나 줄바꿈으로 나눠 적어요)</span><textarea id="b-items" rows="3" placeholder="예: 겨울 이불, 수영복, 여행용 파우치">${esc(bx.items || '')}</textarea></label>
        <label for="b-z">앞에서 안쪽으로 밀어 넣은 거리 (cm)<input id="b-z" type="number" inputmode="decimal" min="0" step=".1" value="${bx.z || 0}"></label>''')
rep('''      return `<div class="boxrow${b.id===selBox?' on':''}" data-act="pick-b" data-id="${b.id}"><span class="nm">${esc(b.name)}</span>''',
'''      return `<div class="boxrow${b.id===selBox?' on':''}" data-act="pick-b" data-id="${b.id}"><span class="nm">${esc(b.name)}${b.items ? `<small>${esc(itemsOf(b).join(', '))}</small>` : ''}</span>''')
rep("    case 'b-name': bx.name = t.value || '수납함'; break;",
    "    case 'b-name': bx.name = t.value || '수납함'; break;\n    case 'b-items': bx.items = t.value; S.example = false; save(true); return;")
rep("'b-w','b-h','b-d','b-z','i-w'", "'b-w','b-h','b-d','b-z','b-items','i-w'")
rep("    case 'dup-b': { const o = f.boxes.find(b => b.id === selBox); const b = {...o, id:uid()};",
    "    case 'dup-b': { const o = f.boxes.find(b => b.id === selBox); const b = {...o, id:uid(), items:''};")
# highlight found box in drawing
rep('''    h += `<g class="box${b.id===selBox?' sel':''}${bad?' bad':''}" data-bid="${b.id}">''',
    '''    h += `<g class="box${b.id===selBox?' sel':''}${bad?' bad':''}${b.id===foundBox?' hit':''}" data-bid="${b.id}">''')

# ================= find sheet + image share =================
rep("function renderAll(){ renderStage(); renderPanel(); renderPlans() }", r"""function renderAll(){ renderStage(); renderPanel(); renderPlans() }

// ---------- 물건 찾기 ----------
const itemsOf = b => (b.items || '').split(/[,\n·]+/).map(x => x.trim()).filter(Boolean);
function boxWhere(f, b){
  const G = geo(f), cx = b.x + b.w / 2, c = G.cells.find(c => cx >= c.x0 - .01 && cx <= c.x1 + .01 && b.y >= c.bottom - .01 && b.y < c.top);
  return `${esc(f.name)}${c ? ` › ${c.no}번 칸${c.name ? ' (' + esc(c.name) + ')' : ''}` : ''} › ${esc(b.name)}${b.z ? ` · 안쪽 ${b.z}cm` : ''}`;
}
const mark = (text, q) => { const i = q ? text.toLowerCase().indexOf(q.toLowerCase()) : -1; return i < 0 ? esc(text) : esc(text.slice(0, i)) + '<mark>' + esc(text.slice(i, i + q.length)) + '</mark>' + esc(text.slice(i + q.length)) };
function findResults(q){
  const out = [], ql = q.trim().toLowerCase();
  for (const f of S.furniture) for (const b of f.boxes){
    const its = itemsOf(b);
    if (!ql){ if (its.length) out.push({f, b, what:its.join(', ')}); continue }
    const hitItems = its.filter(x => x.toLowerCase().includes(ql));
    if (hitItems.length) out.push({f, b, what:hitItems.join(', ')});
    else if (b.name.toLowerCase().includes(ql) || f.name.toLowerCase().includes(ql)) out.push({f, b, what:its.length ? its.join(', ') : b.name});
    else { const G = geo(f), cx = b.x + b.w / 2, c = G.cells.find(c => cx >= c.x0 - .01 && cx <= c.x1 + .01 && b.y >= c.bottom - .01 && b.y < c.top);
      if (c && c.name && c.name.toLowerCase().includes(ql)) out.push({f, b, what:its.length ? its.join(', ') : b.name}) }
  }
  return out;
}
function renderFindList(){
  const el = document.getElementById('fres'); if (!el) return;
  const q = findQ.trim(), res = findResults(q), total = S.furniture.reduce((a, f) => a + f.boxes.length, 0);
  el.innerHTML = res.length ? res.map(r => `<li><button data-act="find-go" data-f="${r.f.id}" data-b="${r.b.id}"><span class="what">${mark(r.what, q)}</span><span class="where">${boxWhere(r.f, r.b)}</span></button></li>`).join('')
    : `<li class="note" style="padding:8px 2px">${q ? `"${esc(q)}"이(가) 든 박스가 없어요.` : total ? '박스를 누르고 "안에 든 것"을 적어 두면 여기서 찾을 수 있어요.' : '가구 속에 수납함을 넣고 "안에 든 것"을 적어 보세요.'}</li>`;
}
function renderFind(){
  const el = document.getElementById('find'); el.hidden = !findOpen; document.body.style.overflow = findOpen || mgr.open ? 'hidden' : '';
  if (!findOpen){ el.innerHTML = ''; return }
  el.innerHTML = `<div class="mgr" role="dialog" aria-modal="true" aria-labelledby="find-t">
    <div class="mgr-head"><h2 id="find-t">물건 찾기 <span class="dim" style="font-weight:400">${esc(S.name)}</span></h2><button class="btn" data-act="find-close">닫기</button></div>
    <label class="find-in" for="find-q"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><input id="find-q" type="search" placeholder="예: 이불, 수영복" value="${esc(findQ)}" autocomplete="off" enterkeyhint="search"></label>
    <ul class="fres" id="fres"></ul></div>`;
  renderFindList();
  setTimeout(() => document.getElementById('find-q')?.focus(), 30);
}
document.getElementById('find').addEventListener('input', e => { if (e.target.id === 'find-q'){ findQ = e.target.value; renderFindList() } });
document.getElementById('find').addEventListener('pointerdown', e => { if (e.target === e.currentTarget){ findOpen = false; renderFind() } });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && findOpen){ findOpen = false; renderFind() } });

// ---------- 그림으로 저장·공유 ----------
function svgToPng(src, title, sub){
  return new Promise((resolve, reject) => {
    const vb = src.viewBox.baseVal, W = 1400, H = Math.round(W * vb.height / vb.width), K = 2.2;
    const cl = src.cloneNode(true), A = [src, ...src.querySelectorAll('*')], B = [cl, ...cl.querySelectorAll('*')];
    const P = ['fill','fill-opacity','stroke','stroke-opacity','stroke-dasharray','stroke-linecap','stroke-linejoin','opacity','font-family','font-size','font-weight','paint-order','display','visibility'];
    A.forEach((el, i) => { const cs = getComputedStyle(el); let st = P.map(k => `${k}:${cs.getPropertyValue(k)}`).join(';');
      const sw = parseFloat(cs.getPropertyValue('stroke-width')) || 0;
      st += cs.getPropertyValue('vector-effect') === 'non-scaling-stroke' ? `;vector-effect:non-scaling-stroke;stroke-width:${sw * K}px` : `;stroke-width:${cs.getPropertyValue('stroke-width')}`;
      B[i].setAttribute('style', st); B[i].removeAttribute('class') });
    cl.setAttribute('width', W); cl.setAttribute('height', H); cl.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
    cl.querySelectorAll('[data-sbid],[data-bid],[data-fid]').forEach(n => { n.removeAttribute('data-sbid'); n.removeAttribute('data-bid'); n.removeAttribute('data-fid') });
    const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(cl)], {type:'image/svg+xml'}));
    const img = new Image();
    img.onload = () => {
      const rs = getComputedStyle(document.documentElement), col = k => rs.getPropertyValue(k).trim();
      const pad = 48, top = 132, cv = document.createElement('canvas'); cv.width = W + pad * 2; cv.height = H + top + 70;
      const g = cv.getContext('2d'), sans = getComputedStyle(document.body).fontFamily;
      g.fillStyle = col('--sheet') || '#fbfbfc'; g.fillRect(0, 0, cv.width, cv.height);
      g.fillStyle = col('--ink') || '#3b4349'; g.font = `600 44px ${sans}`; g.textBaseline = 'alphabetic'; g.fillText(title, pad, 70);
      g.fillStyle = col('--ink-2') || '#7a848a'; g.font = `400 26px ${sans}`; g.fillText(sub, pad, 110);
      g.drawImage(img, pad, top, W, H); URL.revokeObjectURL(url);
      g.font = `500 24px ${sans}`; g.textAlign = 'right'; g.fillText('룸 스케일 · 단위 cm', cv.width - pad, cv.height - 28);
      cv.toBlob(b => b ? resolve(b) : reject(new Error('png')), 'image/png');
    };
    img.onerror = () => { URL.revokeObjectURL(url); reject(new Error('svg')) };
    img.src = url;
  });
}
const isNativeApp = () => !!(window.Capacitor && Capacitor.isNativePlatform && Capacitor.isNativePlatform());
async function shareImage(){
  if (view === 'compare') return;
  const f = getF(sel), inner = view === 'inner' && f, d = new Date();
  const title = inner ? `${f.name} 속 정리` : `${S.name} 배치도`;
  const sub = (inner ? `${f.w}×${f.d}×${f.h} · 앞모습·옆모습 · ` : `방 ${S.room.w}×${S.room.d} · `) + `${d.getFullYear()}.${d.getMonth() + 1}.${d.getDate()}`;
  const name = `룸스케일_${title}.png`.replace(/[\\/:*?"<>|\s]+/g, '_');
  let blob; try{ blob = await svgToPng(svg, title, sub) }catch(e){ toast('그림을 만들지 못했어요. 다시 눌러 주세요'); return }
  try{
    if (isNativeApp()){ // 앱: 파일로 만든 뒤 공유 창 (카톡·갤러리 저장 등)
      const P = Capacitor.Plugins, b64 = await new Promise(r => { const fr = new FileReader(); fr.onload = () => r(String(fr.result).split(',')[1]); fr.readAsDataURL(blob) });
      await P.Filesystem.writeFile({path:name, data:b64, directory:'CACHE'}); const {uri} = await P.Filesystem.getUri({path:name, directory:'CACHE'});
      await P.Share.share({title, files:[uri], dialogTitle:'그림 보낼 곳 고르기'}); return;
    }
    if (window.claude && claude.use){ const dl = await claude.use('downloads'); if (dl){ await dl.save({filename:name, data:blob}); toast('그림을 저장했어요'); return } toast('이 화면에서는 그림을 저장할 수 없어요'); return }
    const file = new File([blob], name, {type:'image/png'});
    if (navigator.canShare && navigator.canShare({files:[file]})){ await navigator.share({files:[file], title}); return }
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); toast('그림을 저장했어요');
  }catch(e){ if (!/cancel|abort|declin/i.test(String(e && (e.name + ' ' + e.message || e)) + String(e && e.code))) toast('그림을 보내지 못했어요. 다시 눌러 주세요') }
}""")

# actions
rep("    case 'plan': switchPlan(t.dataset.id); return;", """    case 'plan': switchPlan(t.dataset.id); return;
    case 'find-open': findOpen = true; renderFind(); return;
    case 'find-close': findOpen = false; renderFind(); return;
    case 'find-go': { findOpen = false; renderFind(); sel = t.dataset.f; selBox = t.dataset.b; foundBox = t.dataset.b; selCell = null; view = 'inner'; zoom = 1; renderAll();
      setTimeout(() => { foundBox = null; if (view === 'inner') renderStage() }, 2500); document.querySelector('.stage').scrollIntoView({block:'start', behavior:'smooth'}); return; }
    case 'share-img': shareImage(); return;""")
rep("  if (e.key === 'Escape' && mgr.open){ mgr.open = false; renderMgr() }", "  if (e.key === 'Escape' && mgr.open){ mgr.open = false; renderMgr() }\n  if (e.key === 'Enter' && e.target.id === 'find-q'){ e.preventDefault(); e.target.blur() }")

# hints
rep("['선반·칸막이는 끌어서 옮겨요',", "['박스를 누르고 \"안에 든 것\"을 적어 두면, 위의 \"물건 찾기\"로 어디 있는지 찾을 수 있어요', '선반·칸막이는 끌어서 옮겨요',")
rep("'그림이 작으면 위의 + 버튼으로 크게 보고, 손가락으로 밀어서 둘러볼 수 있어요']", "'그림이 작으면 위의 + 버튼으로 크게 보고, 손가락으로 밀어서 둘러볼 수 있어요', '\"그림 저장\" 버튼으로 지금 그림을 이미지로 저장하거나 카톡으로 보낼 수 있어요', '가구 추가의 \"자주 쓰는 크기\"에서 침대·이케아 가구를 바로 고를 수 있어요']")

open(p, 'w', encoding='utf-8').write(s)
print('patched')
