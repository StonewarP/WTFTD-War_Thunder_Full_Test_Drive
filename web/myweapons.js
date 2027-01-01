/* WTFTD — My weapons: modified copies of the game's pylon weapons (more explosive, thrust, G, a nuclear charge…).
   Made from the Weapons tab (Modify), kept in user/weapons.json, put on pylons from the loadout picker:
   cfg.pylons[slot] = { w: "<catalog key>", n, cw: "<my weapon id>", nm, mod } (the server uses the weapon's current mod).
   A modified weapon = a file of its own written with the custom aircraft (cdk._custom_weapon).
   Editor: Simple (a few values in friendly units) and Advanced (every value of the weapon file, mod.adv). */
'use strict';

const MW = { list: [], edit: null };
const weErr = msg => { $('#weErr').textContent = msg; $('#weErr').hidden = !msg; };  // the editor's foot line

// Simple fields: the weapon's value (server weapon_base, datamine units) shown in a friendlier unit
const WE_FIELDS = [
  { k: 'e', unit: 'kg', min: 0, max: 1e6 },
  { k: 'kt', unit: 'kt', min: 0, max: 1e5, kinds: ['bomb', 'rocket'] },  // shown even when the weapon has none
  { k: 'force', unit: 'kN', scale: 1000, min: 0, max: 1e4 },
  { k: 'burn', unit: 's', min: 0, max: 600 },
  { k: 'mach', unit: 'Mach', min: 0.1, max: 50 },
  { k: 'g', unit: 'G', min: 1, max: 1000 },
  { k: 'range', unit: 'km', scale: 1000, min: 0, max: 1000 },
  { k: 'mass', unit: 'kg', min: 0.1, max: 1e6 },
];
const ADV_TEXT = /^[A-Za-z0-9_\-./ ]{0,120}$/;  // as cdk.ADV_TEXT
const weShown = (f, base) => (f.kinds ? f.kinds.includes(base.kind) : base[f.k] != null) && (f.k !== 'g' || base.guided);
const weRound = x => Math.round(x * 1000) / 1000;
// the field's unit in the chosen units (Settings, Units): kg -> lb, km -> mi / nm; from the weapon file's unit
const weScale = f => (f.scale || 1) / ufactor(f.unit);
const weUnit = f => ulabel(f.unit);
const weOrig = (f, base) => (base[f.k] ?? 0) / weScale(f);  // in the field's unit

async function loadMyWeapons() {
  try { MW.list = await api('myweapons'); } catch { MW.list = []; }
  if (!Array.isArray(MW.list)) MW.list = [];
  $('#myWeaponCount').textContent = MW.list.length || '';
}
async function persistMyWeapons() {
  $('#myWeaponCount').textContent = MW.list.length || '';
  try { await api('myweapons', { weapons: MW.list }); } catch (e) { toastErr(e); }
}

const myWeaponName = cw => cw.name || I18N.weapon(cw.w);

// "Explosive 3.58 → 500 kg" for each change, from the values saved with the weapon
function myWeaponChanges(cw) {
  const adv = Object.keys(cw.mod?.adv || {}).length;
  return WE_FIELDS.filter(f => cw.mod?.[f.k] != null).map(f => {
    const now = weRound(cw.mod[f.k] / weScale(f));
    const was = cw.base?.[f.k] != null ? weRound(cw.base[f.k] / weScale(f)) : null;
    return `<span class="chip dim">${esc(t('myw.f.' + f.k))} ${was != null ? `${esc(I18N.num(was))} → ` : ''}<b>${esc(I18N.num(now))}</b> ${esc(weUnit(f))}</span>`;
  }).join('') + (adv ? `<span class="chip dim">${esc(t('myw.advChanges', { n: adv }))}</span>` : '');
}

// where a weapon goes on a pylon: "Test drive > Prepare > Loadout > ..."
const mwLoadoutPath = () => `${where('prepare')} > ${t('step.loadout')} > ${t('loadout.custom')}`;

function renderMyWeapons() {
  const el = $('#myWeaponList');
  libHelp('myweapons', t('myw.help', { catalogue: where('weapons'), loadout: mwLoadoutPath() }));
  $('#mwNote').innerHTML = cdkOn() ? '' : `<p class="note-warn">${esc(t('myw.cdkOff', { where: where('settings:cdk') }))} ${cdkSettingsButton()}</p>`;
  if (!LP.weapons) loadWeapons().then(() => { if (LP.weapons && !$('#view-myweapons').classList.contains('hidden')) renderMyWeapons(); });
  const mine = !MW.list.length ? libEmpty('ammo', t('myw.empty'), 'weapons', 'library.toCatalogue') : MW.list.map(cw => `<div class="list-item">
      <div class="list-thumb mw-thumb">${ammoIcon(cw.ic)}</div>
      <div class="list-main"><div class="list-title">${cw.mod?.kt ? '☢ ' : ''}${esc(myWeaponName(cw))}</div>
        <div class="list-sub">${esc(t('myw.basedOn', { name: I18N.weapon(cw.w) }))}</div>
        <div class="mw-changes">${myWeaponChanges(cw)}</div></div>
      <div class="list-actions">
        ${libBtn('data-mwedit', cw.id, 'myw.edit', { ic: 'edit' })}
        ${libBtn('data-mwshare', cw.id, 'share.button', { ic: 'share' })}
        ${libDelete('data-mwdel', cw.id)}</div></div>`).join('');
  el.innerHTML = mine + packageWeaponsHTML();
  $('#mwShareAll').classList.toggle('hidden', MW.list.length < 2);
}

// ------------------------------------------------------------------ share and import (share.js: a code or a .wtftd file)
const mwShareable = cw => ({ w: cw.w, name: cw.name || '', ic: cw.ic || '', c: cw.c || '', mod: cw.mod || {}, base: cw.base || {} });
function mwShare(list) {
  const name = list.length === 1 ? myWeaponName(list[0]) : t('myw.many', { n: list.length });
  return openShareObj({ app: 'WTFTD', v: 2, kind: 'weapon', name, list: list.map(mwShareable) }, name);
}
// a friend's weapons into My weapons, each a new one (their base weapon must be one of this game's pylon weapons)
async function mwImport(data) {
  if (!LP.weapons) await loadWeapons();
  const list = Array.isArray(data.list) ? data.list : [];
  const ok = list.filter(x => x && typeof x.w === 'string' && LP.weapons?.[x.w] && x.mod && typeof x.mod === 'object' && !Array.isArray(x.mod));
  if (!ok.length) throw new Error(t('share.unknownWeapon', { id: list.map(x => x?.w).filter(Boolean).join(', ') || '?' }));
  const str = (s, n) => (typeof s === 'string' ? s.slice(0, n) : '');
  for (const x of ok.reverse()) {
    MW.list.unshift({ id: newId(), w: x.w, name: str(x.name, 80), ic: str(x.ic, 60), c: str(x.c, 30), mod: x.mod,
      base: x.base && typeof x.base === 'object' ? x.base : {}, created: Date.now(), at: Date.now() });
  }
  await persistMyWeapons();
  renderMyWeapons();
  showView('myweapons');
  return ok.length === 1 ? myWeaponName(MW.list[0]) : t('myw.many', { n: ok.length });
}

// the weapons the vehicle packages brought, under their package: any pylon takes them (the loadout picker), and
// Modify makes one of My weapons of them as of the game's (not of a gun: the editor has nothing to change on one)
function packageWeaponsHTML() {
  const byPkg = new Map();
  for (const e of packageWeapons()) byPkg.set(e[1].pkg, [...(byPkg.get(e[1].pkg) || []), e]);
  if (!byPkg.size) return '';
  return `<div class="mw-group"><h3>${esc(t('myw.fromPackages'))}</h3><p class="hint">${esc(t('myw.fromPackagesHint', { where: `${where('mods')} > ${t('mo.vehicles')}` }))}</p></div>
    ${[...byPkg].map(([pkg, list]) => `<div class="opt-group-title">${esc(pkg)}</div>${list.map(([k, w]) => `<div class="list-item">
      <div class="list-thumb mw-thumb">${ammoIcon(w.ic)}</div>
      <div class="list-main"><div class="list-title">${esc(I18N.weapon(k))}</div>
        <div class="mw-changes"><span class="chip dim">${esc(I18N.tOr('wcat.' + w.c, w.c))}</span>${w.g && !w.c.startsWith('aam') ? `<span class="chip dim">${esc(t('guide.' + w.g))}</span>` : ''}${w.m ? `<span class="chip dim">${esc(I18N.num(w.m))} kg</span>` : ''}</div></div>
      <div class="list-actions">
        ${w.md ? `<button class="btn btn-sm btn-ghost" data-mw3d="${esc(k)}">${icon('cube', 'ic-sm')}<span>${esc(t('model.view'))}</span></button>` : ''}
        ${w.c !== 'gun' && !w.pod ? `<button class="btn btn-sm" data-mwbase="${esc(k)}">${icon('edit', 'ic-sm')}<span>${esc(t('myw.modify'))}</span></button>` : ''}</div></div>`).join('')}`).join('')}`;
}

// ------------------------------------------------------------------ editor
// from the Weapons tab: { key, item } (catalog key + armament item); from My weapons: { cw }
async function openWeaponEditor({ key, item = null, cw = null }) {
  key = cw?.w || key;
  let base;
  try { base = await api('weapon-base/' + encodeURIComponent(key)); } catch {
    toast({ title: t('myw.noBase', { where: where('settings:source') }), err: true, ms: 10000, actions: [{ label: t('action.openSettings'), run: () => openSettings('source') }] });
    return;
  }
  const vals = {};
  for (const f of WE_FIELDS.filter(f => weShown(f, base))) {
    const saved = cw?.mod?.[f.k];
    vals[f.k] = weRound(saved != null ? saved / weScale(f) : weOrig(f, base));
  }
  const tree = (base.tree || []).map(([path, type, value]) => ({ path, type, value }));
  const known = new Set(tree.map(x => x.path));
  const adv = Object.fromEntries(Object.entries(cw?.mod?.adv || {}).filter(([p]) => known.has(p)).map(([p, tv]) => [p, tv.v]));
  const wname = item ? arName(item) : I18N.weapon(key);
  MW.edit = { key, base, cw, vals, tree, adv, tab: 'simple', q: '', changedOnly: false,
    ic: cw?.ic || item?.ic || LP.weapons?.[key]?.ic || '', c: cw?.c || LP.weapons?.[key]?.c || '',
    name: cw?.name || t('myw.defaultName', { name: wname }) };
  MW.edit.was = JSON.stringify([weMod(), MW.edit.name]);  // like with like: a saved mod re-read through the rounding could differ
  $('#weTitle').textContent = t(cw ? 'myw.editTitle' : 'myw.newTitle', { name: wname });
  $('#weSave').textContent = t(cw ? 'action.saveChanges' : 'action.saveLibrary');
  $('#weSave').title = cw ? '' : t('action.saveTo', { name: t('nav.myWeapons') });
  renderWeaponEditor();
  $('#dlgWeaponEdit').returnValue = '';  // a closed dialog keeps its last value
  weErr('');
  $('#dlgWeaponEdit').showModal();
}

function renderWeaponEditor() {
  const ed = MW.edit;
  const nAdv = Object.keys(ed.adv).length;
  $('#weBody').innerHTML = `
    <label class="we-name"><span>${esc(t('myw.name'))}</span><input type="text" id="weName" value="${esc(ed.name)}" maxlength="80" spellcheck="false"></label>
    <div class="seg we-view">
      <button type="button"${ed.tab === 'simple' ? ' class="active"' : ''} data-wetab="simple">${esc(t('myw.simple'))}</button>
      <button type="button"${ed.tab === 'adv' ? ' class="active"' : ''} data-wetab="adv">${esc(t('myw.advanced', { n: ed.tree.length }))}<span class="tab-count" id="weAdvCount">${nAdv || ''}</span></button>
    </div>
    ${ed.tab === 'simple' ? simpleEditorHTML() : advEditorHTML()}`;
}

function simpleEditorHTML() {
  const { base, vals, adv } = MW.edit, nAdv = Object.keys(adv).length;
  const fields = WE_FIELDS.filter(f => weShown(f, base));
  const presets = ['x2', 'x10', 'absurd', ...(fields.some(f => f.k === 'kt') ? ['nuke'] : []), 'reset'];
  return `<div class="we-presets"><span class="ar-lbl">${esc(t('myw.presets'))}</span>
      ${presets.map(p => `<button type="button" class="btn btn-ghost btn-sm" data-wepreset="${p}">${esc(t('myw.p.' + p))}</button>`).join('')}</div>
    ${nAdv ? `<p class="muted we-wins">${esc(t('myw.advWins', { n: nAdv }))} <button type="button" class="btn btn-ghost btn-sm" data-weadvsee>${esc(t('myw.advSee'))}</button></p>` : ''}
    <div class="we-rows">${fields.map(f => {
      const orig = weRound(weOrig(f, base));
      const changed = Math.abs((vals[f.k] ?? 0) - orig) > 1e-9;
      const hint = I18N.tOr('myw.h.' + f.k, '');
      return `<div class="we-row${changed ? ' changed' : ''}" title="${esc(hint)}">
        <div class="we-lbl"><b>${esc(t('myw.f.' + f.k))}</b><small>${esc(hint)}</small></div>
        <span class="we-orig">${esc(t('myw.original', { value: f.k === 'kt' && !orig ? t('myw.none') : `${I18N.num(orig)} ${weUnit(f)}` }))}</span>
        <label class="we-in"><input type="text" inputmode="decimal" value="${I18N.field(vals[f.k])}" data-wefield="${f.k}" spellcheck="false"><i>${esc(weUnit(f))}</i></label>
        <span class="we-quick">${f.k === 'kt' ? [5, 30, 1600].map(x => `<button type="button" class="btn btn-ghost btn-sm" data-weset="${f.k}" data-v="${x}">${x}</button>`).join('')
          : [2, 5, 10].map(x => `<button type="button" class="btn btn-ghost btn-sm" data-wemul="${f.k}" data-v="${x}">×${x}</button>`).join('')}
          <button type="button" class="btn btn-ghost btn-sm" data-wereset="${f.k}"${changed ? '' : ' hidden'}>${esc(t('action.reset'))}</button></span>
        <small class="field err"></small></div>`;
    }).join('')}</div>
    <p class="hint">${esc(t('myw.editHint', { where: mwLoadoutPath() }))}</p>`;
}

// ------------------------------------------------------------------ advanced: every value of the weapon file
const advFmt = (type, v) => type === 'b' ? (v ? 'yes' : 'no') : Array.isArray(v) ? v.map(x => weRound(x)).join(', ') : type === 't' ? v : String(weRound(v));
const advSame = (type, a, b) => Array.isArray(a) ? Array.isArray(b) && a.length === b.length && a.every((x, i) => Math.abs(x - b[i]) < 1e-9)
  : type === 'r' || type === 'i' ? Math.abs(a - b) < 1e-9 : a === b;
const advName = path => path.split('/').pop();
const advHelp = x => I18N.tOr('mywk.' + advName(x.path), '') || t('myw.advUnknown', { path: x.path, value: advFmt(x.type, x.value) });
const advBlock = path => {  // "rocket/guidance/opticalSeeker" -> "Missile / rocket › Guidance › IR / optical seeker"
  if (!path) return '-';
  return path.split('/').map(b => I18N.tOr('mywb.' + b, b)).join(' › ');
};

function advEditorHTML() {
  const ed = MW.edit;
  return `<p class="hint we-advhint">${esc(t('myw.advHint'))}</p>
    <div class="we-advtools">
      <label class="search">${icon('search')}<input type="search" id="weAdvSearch" value="${esc(ed.q)}" placeholder="${esc(t('myw.advSearch'))}" autocomplete="off" spellcheck="false"></label>
      <label class="switch"><input type="checkbox" id="weAdvChanged"${ed.changedOnly ? ' checked' : ''}><span class="sw"></span><span>${esc(t('myw.advChangedOnly'))}</span></label>
    </div>
    <div class="we-advlist" id="weAdvList">${advListHTML()}</div>`;
}

function advListHTML() {
  const ed = MW.edit;
  const q = norm(ed.q);
  const groups = new Map();
  for (const x of ed.tree) {
    if (ed.changedOnly && !(x.path in ed.adv)) continue;
    const block = x.path.includes('/') ? x.path.slice(0, x.path.lastIndexOf('/')) : '';
    if (q && !norm(x.path + ' ' + I18N.tOr('mywk.' + advName(x.path), '') + ' ' + advBlock(block)).includes(q)) continue;
    if (!groups.has(block)) groups.set(block, []);
    groups.get(block).push(x);
  }
  if (!groups.size) return `<p class="hint">${esc(t('myw.advNone'))}</p>`;
  return [...groups].map(([block, rows]) => `<div class="we-advgroup"><div class="opt-group-title" title="${esc(block)}">${esc(advBlock(block))}</div>
    ${rows.map(advRowHTML).join('')}</div>`).join('');
}

function advRowHTML(x) {
  const ed = MW.edit;
  const changed = x.path in ed.adv;
  const v = changed ? ed.adv[x.path] : x.value;
  const help = advHelp(x);
  const attrs = `data-weadv="${esc(x.path)}" data-t="${x.type}"`;
  const input = x.type === 'b' ? `<label class="switch"><input type="checkbox" ${attrs}${v ? ' checked' : ''}><span class="sw"></span></label>`
    : x.type === 'r' || x.type === 'i' ? `<input type="text" inputmode="decimal" value="${v}" ${attrs} spellcheck="false">`  // as in the file, like Game:
      : `<input type="text" value="${esc(advFmt(x.type, v))}" ${attrs} spellcheck="false">`;
  return `<div class="we-arow${changed ? ' changed' : ''}" title="${esc(help)}">
    <div class="we-alb"><code>${esc(advName(x.path))}</code><small>${esc(I18N.tOr('mywk.' + advName(x.path), ''))}</small></div>
    <span class="we-orig">${esc(t('myw.original', { value: advFmt(x.type, x.value) }))}</span>
    <span class="we-ain">${input}</span>
    <button type="button" class="btn btn-ghost btn-sm" data-weadvreset="${esc(x.path)}"${changed ? '' : ' hidden'}>${esc(t('action.reset'))}</button>
    <small class="field err"></small></div>`;
}

// an input's value in the file's type, undefined when not valid
function advParse(el) {
  const type = el.dataset.t;
  if (type === 'b') return el.checked;
  if (type === 'r' || type === 'i') {
    const x = type === 'i' ? Math.round(I18N.parse(el.value)) : I18N.parse(el.value);
    return Number.isFinite(x) ? x : undefined;
  }
  if (type === 't') return ADV_TEXT.test(el.value) ? el.value : undefined;
  const parts = el.value.split(/[,;\s]+/).filter(Boolean).map(Number);
  return parts.length === +type.slice(1) && parts.every(Number.isFinite) ? parts : undefined;
}

function advInput(el) {
  const ed = MW.edit, path = el.dataset.weadv;
  const x = ed.tree.find(r => r.path === path);
  if (!x) return;
  const v = advParse(el);
  const row = el.closest('.we-arow');
  el.classList.toggle('bad', v === undefined);
  row.querySelector('.field.err').textContent = v === undefined ? t('myw.badValue') : '';
  if (v === undefined) return;
  if (advSame(x.type, v, x.value)) delete ed.adv[path]; else ed.adv[path] = v;
  row.classList.toggle('changed', path in ed.adv);
  row.querySelector('[data-weadvreset]').hidden = !(path in ed.adv);
  $('#weAdvCount').textContent = Object.keys(ed.adv).length || '';
}

// ------------------------------------------------------------------ simple: presets, saving
function weClamp(f, x) { return weRound(Math.min(f.max * ufactor(f.unit), Math.max(f.min * ufactor(f.unit), +x || 0))); }  // limits in metric

function wePreset(p) {
  const { base, vals } = MW.edit;
  const fields = WE_FIELDS.filter(f => weShown(f, base));
  for (const f of fields) {
    const orig = weOrig(f, base);
    if (p === 'reset') vals[f.k] = weRound(orig);
    else if (p === 'nuke') { if (f.k === 'kt') vals.kt = 20; }
    else if (f.k === 'kt' || f.k === 'mass') continue;  // never by a multiplier: the weight makes it slower
    else if (p === 'x2' || p === 'x10') vals[f.k] = weClamp(f, orig * (p === 'x2' ? 2 : 10));
    else if (p === 'absurd') {  // what r11 showed in game: very fast, 100 G turns, huge blast
      const target = { e: orig * 100, force: orig * 5, burn: orig * 2, mach: Math.max(orig, 6), g: Math.max(orig, 100), range: orig * 3 }[f.k];
      if (target != null) vals[f.k] = weClamp(f, target);
    }
  }
}

// the changes to save, in the weapon file's units; G also raises the autopilot and the fins (the turn needs all three)
function weMod() {
  const { base, vals, adv, tree } = MW.edit;
  const mod = {};
  for (const f of WE_FIELDS.filter(f => weShown(f, base))) {
    const v = weClamp(f, vals[f.k]);
    if (f.k === 'kt') { if (v > 0 && Math.abs(v - (base.kt || 0)) > 1e-9) mod.kt = v; continue; }
    if (Math.abs(v - weRound(weOrig(f, base))) > 1e-9) mod[f.k] = weRound(v * weScale(f));
  }
  if (mod.g != null) {
    if (base.gReq != null) mod.gReq = mod.g;
    if (base.fins != null && base.g) mod.fins = weRound(Math.min(1000, base.fins * mod.g / base.g));
  }
  const types = new Map(tree.map(x => [x.path, x.type]));
  const a = Object.fromEntries(Object.entries(adv).filter(([p]) => types.has(p)).map(([p, v]) => [p, { t: types.get(p), v }]));
  if (Object.keys(a).length) mod.adv = a;
  return mod;
}

async function saveWeaponEditor() {
  const ed = MW.edit;
  const mod = weMod();
  if (!Object.keys(mod).length) { weErr(t('myw.noChange')); return false; }
  const name = ($('#weName').value || '').trim().slice(0, 80) || ed.name;
  const snapshot = Object.fromEntries(WE_FIELDS.filter(f => ed.base[f.k] != null).map(f => [f.k, ed.base[f.k]]));
  const cw = ed.cw || { id: newId(), w: ed.key, created: Date.now() };
  Object.assign(cw, { name, ic: ed.ic, c: ed.c, mod, base: snapshot, at: Date.now() });
  if (!ed.cw) MW.list.unshift(cw);
  await persistMyWeapons();
  renderMyWeapons();
  if (S.sel) renderDrawer();  // its pylons may hold it
  toast({ title: t('action.saved', { name: t('nav.myWeapons'), item: name }),
    actions: $('#view-myweapons').classList.contains('hidden') ? [{ label: t('action.openTab', { name: t('nav.myWeapons') }), run: () => showView('myweapons') }] : [] });
  return true;
}

function bindMyWeapons() {
  loadMyWeapons();
  $('#mwImport').addEventListener('click', openImport);
  $('#btnMwLoadout').addEventListener('click', () => (S.pick.vehicle ? goStep('prepare', { section: 'loadout' }) : showView('vehicles')));
  $('#mwShareAll').addEventListener('click', () => mwShare(MW.list));
  $('#myWeaponList').addEventListener('click', async e => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.mwbase) return openWeaponEditor({ key: b.dataset.mwbase });  // a package's weapon
    if (b.dataset.mw3d) return openModel('name', LP.weapons?.[b.dataset.mw3d]?.md, I18N.weapon(b.dataset.mw3d));
    const cw = MW.list.find(x => x.id === (b.dataset.mwedit || b.dataset.mwdel || b.dataset.mwshare));
    if (!cw) return;
    if (b.dataset.mwshare) mwShare([cw]);
    else if (b.dataset.mwedit) openWeaponEditor({ cw });
    else {
      const back = takeOut(() => MW.list, cw);
      await persistMyWeapons();
      renderMyWeapons();
      undoToast({ title: t('action.deleted', { name: myWeaponName(cw) }), undo: async () => { back(); await persistMyWeapons(); renderMyWeapons(); } });
    }
  });
  const dlg = $('#dlgWeaponEdit');
  dlg.addEventListener('close', () => {  // X, Cancel or Esc with changes: they can be taken back
    const ed = MW.edit;
    if (!ed || dlg.returnValue === 'ok' || JSON.stringify([weMod(), ed.name]) === ed.was) return;
    undoToast({ title: t('myw.discarded', { name: ed.name }), undo: () => { MW.edit = ed; renderWeaponEditor(); weErr(''); dlg.showModal(); } });
  });
  dlg.addEventListener('click', e => {
    const b = e.target.closest('button[type=button]');
    if (!b || !MW.edit) return;
    const ed = MW.edit;
    ed.name = $('#weName').value;
    if (b.dataset.weadvsee !== undefined) { ed.tab = 'adv'; ed.changedOnly = true; return renderWeaponEditor(); }
    if (b.dataset.wetab) { ed.tab = b.dataset.wetab; return renderWeaponEditor(); }
    if (b.dataset.weadvreset) { delete ed.adv[b.dataset.weadvreset]; $('#weAdvList').innerHTML = advListHTML(); $('#weAdvCount').textContent = Object.keys(ed.adv).length || ''; return; }
    const f = WE_FIELDS.find(x => x.k === (b.dataset.wemul || b.dataset.weset || b.dataset.wereset));
    if (b.dataset.wepreset) wePreset(b.dataset.wepreset);
    else if (f && b.dataset.wemul) ed.vals[f.k] = weClamp(f, weOrig(f, ed.base) * +b.dataset.v);
    else if (f && b.dataset.weset) ed.vals[f.k] = weClamp(f, +b.dataset.v);
    else if (f && b.dataset.wereset !== undefined) ed.vals[f.k] = weRound(weOrig(f, ed.base));
    else return;
    renderWeaponEditor();
  });
  dlg.addEventListener('input', e => {
    const el = e.target, ed = MW.edit;
    if (!ed) return;
    weErr('');
    if (el.id === 'weName') { ed.name = el.value; return; }
    if (el.id === 'weAdvSearch') { ed.q = el.value; $('#weAdvList').innerHTML = advListHTML(); return; }
    if (el.dataset.weadv && el.type !== 'checkbox') return advInput(el);
    const k = el.dataset.wefield;
    if (!k) return;
    const x = el.value.trim() === '' ? 0 : I18N.parse(el.value);
    el.classList.toggle('bad', !Number.isFinite(x));
    el.closest('.we-row').querySelector('.field.err').textContent = Number.isFinite(x) ? '' : t('myw.badValue');
    if (!Number.isFinite(x)) return;
    ed.vals[k] = x;
    const f = WE_FIELDS.find(x => x.k === k);
    const changed = Math.abs(ed.vals[k] - weRound(weOrig(f, ed.base))) > 1e-9, row = el.closest('.we-row');
    row.classList.toggle('changed', changed);
    row.querySelector('[data-wereset]').hidden = !changed;
  });
  dlg.addEventListener('change', e => {
    const el = e.target, ed = MW.edit;
    if (!ed) return;
    if (el.id === 'weAdvChanged') { ed.changedOnly = el.checked; $('#weAdvList').innerHTML = advListHTML(); return; }
    if (el.dataset.weadv && el.type === 'checkbox') advInput(el);
  });
  dlg.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.id === 'weAdvSearch') e.preventDefault(); });  // Enter while searching would save
  $('#weForm').addEventListener('submit', async e => {
    if (e.submitter?.value !== 'ok') return;
    e.preventDefault();
    const bad = $('#weBody input.bad');
    if (bad) { weErr(t('myw.fixFirst')); bad.focus(); return; }
    if (await saveWeaponEditor()) dlg.close('ok');
  });
}
