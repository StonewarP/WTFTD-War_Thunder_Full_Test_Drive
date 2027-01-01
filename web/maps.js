/* WTFTD — maps tab and the vehicle + map bar.
   The mission is a vehicle and a map / scenario, picked in any order: the vehicle in its tab (its setup —
   loadout, ammo, cheats… — stays in its panel), the map here or in the panel's first step.
   S.pick = { vehicle, scenario, variant } (remembered); the open vehicle's setup follows S.pick.scenario.
   Saved variants (S.variants, user/variants.json) = { id, name, sid, edits }: a scenario and its map edits. */
'use strict';

const MP = { kind: '', q: '', sec: 'official', secTouched: false, setOpen: false, thumbs: new Map(), observer: null };
// kind filters of the maps tab ('fit' = scenarios made for the picked vehicle)
const MAP_KINDS = ['ground', 'air', 'heli', 'ship', 'boat'];

function savePick() { store.set('pick', S.pick); }

// the map's settings, for any vehicle (and kept in saved variants)
const MAP_DEFAULTS = { environment: '', weather: '', enemies: '', heading: '', ticketLoss: '', aiRoutes: '' };
const mapDefaults = () => JSON.parse(JSON.stringify(MAP_DEFAULTS));
S.map = Object.assign(mapDefaults(), store.get('mapset', {}));
delete S.map.targets;  // the former "Training targets" (now Vehicles by BR in the map editor)
function saveMap() { store.set('mapset', S.map); }

// the mission's own options: type, and a title / file name kept for the vehicle + map they were written for
function missionKey() { return [S.pick.vehicle || S.cfg?.vehicle, S.pick.scenario, S.pick.variant || ''].join('|'); }
// difficulty ('' = the game's briefing asks) and diffSet {difficulty: {setting: value}} hold for every mission, like its type
S.mission = Object.assign({ missionType: '', title: '', fileName: '', description: '', key: '', difficulty: '', diffSet: {} }, store.get('mission', {}));
function missionOpts() {
  const own = S.mission.key === missionKey(), d = S.mission.difficulty || '';
  return { missionType: S.mission.missionType || S.status.settings?.missionType || 'singleMission',
    title: own ? S.mission.title : '', fileName: own ? S.mission.fileName : '', description: own ? S.mission.description || '' : '',
    difficulty: d, difficultySettings: d ? S.mission.diffSet?.[d] || {} : undefined };
}
function saveMission() { store.set('mission', S.mission); }

// a mission's own setup (My missions → Load) brings its map settings back
function mapFromSetup(cfg) {
  const ch = cfg.cheats || {};
  S.map = {
    environment: cfg.environment || '', weather: cfg.weather || '',
    enemies: ch.hostileEnemies ? 'hostile' : ch.passiveEnemies ? 'passive' : '',
    heading: cfg.heading == null ? '' : cfg.heading, ticketLoss: cfg.ticketLoss || '', aiRoutes: cfg.aiRoutes || '',
  };
  saveMap();
  const d = DIFFS.includes(cfg.difficulty) ? cfg.difficulty : '';
  S.mission = { missionType: cfg.missionType || '', title: cfg.title || '', fileName: cfg.fileName || '', description: cfg.description || '', key: '',
    difficulty: d, diffSet: d ? { ...S.mission.diffSet, [d]: clone(cfg.difficultySettings || {}) } : S.mission.diffSet || {} };
  setTimeout(() => { S.mission.key = missionKey(); saveMission(); });  // once the pick holds the mission's vehicle and map
}

const pickedVehicle = () => S.byId.get(S.pick.vehicle) || null;
const pickedScenario = () => S.scenarios.find(s => s.id === S.pick.scenario) || null;
const scenarioFits = (s, v) => !v || kindsFor(v.c).includes(s.kind);
const scenarioName = s => (s.title ? t(s.title) : I18N.map(s.map));
// a map's name; the hangar levels have none in the game's files: their scenarios' title then
const mapName = (map, list) => (I18N.map(map) !== map ? I18N.map(map) : list?.[0]?.title ? t(list[0].title) : map);

const clone = o => JSON.parse(JSON.stringify(o));
const sameEdits = (a, b) => JSON.stringify(a || {}) === JSON.stringify(b || {});
const savedVariant = () => (S.variants || []).find(x => x.id === S.pick.variant) || null;
const editsCount = e => (e ? Object.keys(e.units || {}).length + (e.add || []).length + (e.player ? 1 : 0) + Object.keys(e.areas || {}).length + (e.ai ? 1 : 0) : 0);

async function loadVariants() {
  try { S.variants = await api('variants'); } catch { S.variants = []; }
  if (S.pick.variant && !savedVariant()) { S.pick.variant = ''; savePick(); }
}
async function persistVariants() {
  try { await api('variants', { variants: S.variants }); } catch (e) { toastErr(e); }
  $('#myMapCount').textContent = (S.variants || []).length || '';
  if (!$('#view-mymaps').classList.contains('hidden')) renderMyMaps();
}

// the picked saved variant's edits into a setup of its scenario that has none of its own
function applyPickedVariant(cfg) {
  const sv = savedVariant();
  if (cfg && sv && sv.sid === cfg.scenario && (!cfg.edits || cfg.edits.sid !== sv.sid)) cfg.edits = clone(sv.edits);
}

// the open vehicle's setup takes the picked scenario (and a saved variant's edits)
function pickScenario(id, variantId = '') {
  if (!S.scenarios.some(s => s.id === id)) return;
  const was = S.pick.variant;
  const again = !!variantId && was === variantId;  // the chosen saved map again: its unsaved changes stay
  S.pick.scenario = id;
  S.pick.variant = variantId || '';
  savePick();
  // the open panel takes it when it suits its vehicle, or when that vehicle is the mission's (or there is none)
  const pv = S.byId.get(S.cfg?.vehicle);
  if (S.cfg && (!pv || pv.id === S.pick.vehicle || scenarioFits(S.scenarios.find(s => s.id === id), pv))) {
    S.cfg.scenario = id;
    const sv = savedVariant();
    if (sv) { if (!again || S.cfg.edits?.sid !== id) S.cfg.edits = clone(sv.edits); }
    else if (was && S.cfg.edits?.sid === id) S.cfg.edits = null;  // back to the official variant: no edits
  }
  const sv = savedVariant();
  if (sv) { if (!again) S.map = Object.assign(mapDefaults(), clone(sv.map || {})); }
  else if (was) S.map = mapDefaults();
  saveMap();
  if (S.sel) renderDrawer();
  renderPickbar();
  if (!$('#view-maps').classList.contains('hidden')) renderMaps();
}

function pickVehicle(id) {
  S.pick.vehicle = id || '';
  savePick();
  renderPickbar();
  if (S.sel) renderDrawer();
}

// the open panel's vehicle becomes the mission's; the map changes only when the picked one doesn't suit it
function selectVehicle(id, { ownMap = false } = {}) {
  const v = S.byId.get(id);
  if (!v) return;
  const ps = pickedScenario();
  const vc = S.cfg?.vehicle === id ? S.cfg : S.cfgs.get(id);  // the vehicle's setup: open panel, or kept one
  let own = vc?.scenario || '';
  const ownScen = S.scenarios.find(s => s.id === own);
  if (!ownMap && (!ownScen || !scenarioFits(ownScen, v))) own = (scenariosFor(v, false)[0] || S.scenarios[0])?.id || '';
  if (own && (ownMap || (ps && !scenarioFits(ps, v)))) {
    if (ps && !ownMap && own !== ps.id) toast({ title: t('pick.switched', { map: scenarioName(ps), other: scenarioName(S.scenarios.find(s => s.id === own)) }), ms: 6000 });
    if (own !== S.pick.scenario) { S.pick.scenario = own; S.pick.variant = ''; }
  }
  S.pick.vehicle = id;
  if (vc && S.pick.scenario) vc.scenario = S.pick.scenario;
  savePick();
  renderPickbar();
  if (S.sel) renderDrawer();
}

// the picked vehicle's setup, without changing the open panel's
async function pickedCfg(v) {
  if (S.cfg?.vehicle === v.id) return S.cfg;
  let c = S.cfgs.get(v.id);
  if (!c) {
    let d = S.details.get(v.id);
    if (!d) {
      try { d = await api('vehicle/' + encodeURIComponent(v.id)); S.details.set(v.id, d); }
      catch (e) { toastErr(e); return null; }
    }
    c = defaultCfg(v, d);
    S.cfgs.set(v.id, c);
  }
  c.edits = S.cfg ? S.cfg.edits : c.edits;  // the map's latest edits
  return c;
}

// ------------------------------------------------------------------ Test drive's page: the vehicle, its setup and the map side by side
const boardHTML = {};  // each card as last written: a change elsewhere does not redraw its pictures
function boardCard(id, html) {
  if (boardHTML[id] === html) return;
  $(id).innerHTML = boardHTML[id] = html;
  observeThumbs($(id));
}

// a line of the board: what it is, what it holds now; a click opens where it is changed
function boardRow(attrs, title, value, { set = false, warn = false, off = '' } = {}) {
  return `<button class="bd-row" ${attrs}${off ? ` disabled title="${esc(off)}"` : ''}><span><b>${esc(title)}</b><small class="${warn ? 'warn' : set ? 'set' : ''}">${esc(value)}</small></span>${icon('chev', 'ic-sm')}</button>`;
}

function renderPickbar() {
  const v = pickedVehicle(), s = pickedScenario(), sv = savedVariant();
  const d = v && S.details.get(v.id), c = v && (S.cfg?.vehicle === v.id ? S.cfg : S.cfgs.get(v.id));
  const head = (kind, name, sub, empty) => `<div class="bd-id"><div><h3>${esc(name)}</h3><p>${sub}</p></div>
    ${empty ? '' : `<button class="btn btn-sm" data-pk="${kind}">${esc(t('action.change'))}</button><button class="icon-btn" data-pk-clear="${kind}" title="${esc(t('action.remove'))}">${icon('x', 'ic-sm')}</button>`}</div>`;
  const none = (kind, ic, key, hint) => `<button class="bd-none" data-pk="${kind}">${icon(ic, 'ic-xl')}<b>${esc(t(key))}</b><span>${esc(t(hint))}</span></button>`;
  const stats = v ? statKeys(v.c).filter(k => v.s?.[k] != null && !STATS[k].eco && !STATS[k].dup).slice(0, 4) : [];
  boardCard('#bdVehicle', v ? `<button class="bd-pic" data-pk="vehicle" title="${esc(t('prepare.change'))}">${unitImgTag(v.id, true)}</button>
    ${head('vehicle', I18N.unit(v.id), esc([className(v.k), v.r && t('rank', { r: ROMAN[v.r] || v.r }), 'BR ' + fmtBR(v.br?.[S.f.brMode])].filter(Boolean).join(', ')))}
    <dl class="bd-stats">${stats.map(k => `<div><dt>${esc(statLabel(k, v.c))}</dt><dd>${esc(fmtStat(k, statAt(v, k)))}</dd></div>`).join('')}</dl>
    ${boardRow('data-go="prepare" data-sec="sheet"', t('prepare.sheet'), t('prepare.sheetSum'))}` : none('vehicle', 'ground', 'pick.chooseVehicle', 'drive.vehicleHint'));

  const sum = prepSummaries(v, d, c), off = v ? '' : t('drive.needVehicle');
  const secs = [['loadout', 'step.loadout'], ['ammo', 'step.ammo'], ['mods', 'step.mods'], ['cheats', 'step.cheats'],
    ...(!v || ['air', 'heli'].includes(v.c) ? [['conditions', 'step.start']] : []), ['advanced', 'step.advanced']];
  boardCard('#bdSetup', `<div class="bd-id bd-title"><div><h3>${esc(t('drive.setup'))}</h3></div><button class="btn btn-sm" data-pk-setups>${esc(t('nav.myVehicles'))}</button></div>
    ${secs.map(([k, title]) => boardRow(`data-go="prepare" data-sec="${k}"`, t(title), sum[k], { set: sum.set[k], warn: sum.warn[k], off })).join('')}`);

  const edits = s ? editCount(s.id) : 0, noMap = s ? '' : t('maps.needMap'), set = mapSetSum();
  const mapRows = boardRow('data-pk-edit', t('drive.units'), edits ? t('editor.changes', { n: edits }) : t('maps.unitsScenario'), { set: !!edits, off: noMap })
    + boardRow('data-go="maps" data-sec="set"', t('mapset.title'), set, { set: set !== t('maps.unitsScenario'), off: noMap })
    + boardRow('data-go="launch"', t('mission.title'), missionLine(), { set: !!missionOpts().title || !!S.mission.difficulty });
  boardCard('#bdMap', (s ? `<button class="bd-pic bd-map" data-pk="map" data-level="${esc(s.map)}" title="${esc(t('pick.chooseMap'))}"></button>
    ${head('map', sv ? sv.name : scenarioName(s), esc([t('kind.' + s.kind), sv && t('variant.of', { name: scenarioName(s) })].filter(Boolean).join(', ')))}
    ${scenarioFits(s, v) ? '' : `<div class="mp-warn">${esc(t('pick.mismatch'))} <button class="btn btn-sm" data-pk-fit>${esc(t('launch.fitMap'))}</button></div>`}`
    : none('map', 'map', 'pick.chooseMap', 'drive.mapHint')) + mapRows);
  renderLaunch();
}

// the mission's title and difficulty in one line
const missionLine = () => (missionOpts().title || autoMissionTitle()) + ' · ' + (S.mission.difficulty ? I18N.diff(S.mission.difficulty) : t('mission.diffInGame'));

// the last mission created (S.lastGen) against the picked pair: '' none for it, 'created', or 'changed' since (sig null: the pair alone answers)
function genState(g, key, sig) { return !g || g.key !== key ? '' : sig && g.sig !== sig ? 'changed' : 'created'; }

// the title a mission gets when none is typed
function autoMissionTitle() {
  const vid = pickedVehicle()?.id || '';
  return vid ? autoTitleFor({ vehicle: vid, scenario: S.pick.scenario }) : 'Test Drive: …';  // the picked pair, its setup loaded or not
}

function renderLaunch() {
  const v = pickedVehicle(), s = pickedScenario();
  const key = missionKey();
  const sig = S.lastGen?.key === key && S.cfg?.vehicle === S.pick.vehicle && S.cfg?.scenario === S.pick.scenario ? JSON.stringify(missionPayload()) : null;
  const state = v && s ? genState(S.lastGen, key, sig) : '', created = state === 'created';
  const title = missionOpts().title || autoMissionTitle();
  const ti = $('[data-mo="title"]');
  if (ti) ti.placeholder = autoMissionTitle();  // an attribute only, never Mission options' markup: typing keeps focus
  $('#missionSum').textContent = missionLine();
  const g = S.lastGen, note = state ? genNote(g) : '';
  $('#launchWhere').innerHTML = !state ? (v && s ? `<b>${esc(title)}</b><p class="muted">${esc(t('drive.where', { title }))}</p>` : `<p class="muted">${esc(t('combo.needBoth'))}</p>`)
    : `<div class="ln-done${created ? '' : ' warn'}">${icon('check', 'ic-sm')}<div>
      <b>${esc(t('toast.generated', { file: g.file }))}</b><span>${esc(t('drive.where', { title: g.title }))}</span>
      ${note ? `<p>${esc(note.trim())}</p>` : ''}${created ? '' : `<p class="ln-changed">${esc(t('launch.changed'))}</p>`}
      <div class="ln-acts">${S.gameRunning === true ? `<span class="pill ok"><span class="dot"></span>${esc(t('status.running'))}</span>`
        : `<button class="btn${created ? ' btn-primary' : ''}" data-ln-launch>${icon('play')}<span>${esc(t('action.launch'))}</span></button>`}
        <button class="btn" data-ln-folder>${icon('folder')}<span>${esc(t('action.openFolder'))}</span></button></div></div></div>`;

  const go = $('[data-pk-go]'), save = $('[data-pk-save]');
  // the board's button is always the next step: a vehicle, a map, then the mission itself
  const next = !v ? 'vehicles' : !s ? 'maps' : '';
  go.dataset.next = next;
  go.classList.toggle('again', created);
  go.querySelector('use').setAttribute('href', next ? '#i-chev' : created ? '#i-refresh' : '#i-play');
  go.querySelector('span').textContent = t(S.generating ? 'action.generating' : !v ? 'pick.chooseVehicle' : !s ? 'drive.next.map' : created ? 'action.createAgain' : 'action.generate');
  go.disabled = !next && (!S.status?.gameFound || !!S.generating);
  save.disabled = !v || !s;
  save.title = t('action.saveTo', { name: t('nav.missions') });
  $('#launchWhy').innerHTML = v && s && !S.status?.gameFound ? `${esc(t('game.notFound'))} <button class="btn btn-sm" data-open-settings="game">${esc(t('action.setGameDir'))}</button>` : '';
}

async function createFromPick(btn) {
  const v = pickedVehicle(), s = pickedScenario();
  if (!v || !s || S.generating) return;
  S.generating = true;  // from the details fetch on: a second click meanwhile creates nothing
  renderLaunch();
  try {
    const c = await pickedCfg(v);
    if (!c) return;
    c.scenario = s.id;
    applyPickedVariant(c);
    const open = S.cfg;
    S.cfg = c;  // the mission is the picked vehicle's setup on the picked map
    try { await generate(btn); } finally { S.cfg = open || c; }
  } finally {
    if (S.generating) { S.generating = false; renderLaunch(); }  // an exit before generate's own finally
  }
}

function onPickbarClick(e) {
  const go = e.target.closest('[data-go]');
  if (go?.dataset.sec === 'set') { MP.setOpen = true; return goStep('maps').then(() => $('#mapDlgBody [data-mfold="set"]')?.scrollIntoView({ block: 'center' })); }
  if (go) return goStep(go.dataset.go, { section: go.dataset.sec });
  if (e.target.closest('[data-pk-setups]')) return showView('setups');
  if (e.target.closest('[data-pk-edit]')) return setupForScenario(S.pick.scenario, S.pick.variant).then(ok => ok && openEditor());
  if (e.target.closest('[data-pk-fit]')) { MP.kind = 'fit'; MP.touched = true; return goStep('maps'); }
  const clear = e.target.closest('[data-pk-clear]');
  if (clear) {
    e.stopPropagation();
    if (clear.dataset.pkClear === 'vehicle') pickVehicle('');
    else { S.pick.scenario = ''; S.pick.variant = ''; savePick(); renderPickbar(); if (!$('#view-maps').classList.contains('hidden')) renderMaps(); }
    return;
  }
  const make = e.target.closest('[data-pk-go]');
  if (make) return make.dataset.next ? goStep(make.dataset.next) : createFromPick(make);
  if (e.target.closest('[data-pk-save]')) return saveCombo();
  if (e.target.closest('[data-ln-launch]')) return launchGame();
  if (e.target.closest('[data-ln-folder]')) return openMissionsFolder();
  const slot = e.target.closest('[data-pk]');
  if (!slot) return;
  if (slot.dataset.pk === 'map') return goStep('maps');
  showView('vehicles');
  if (S.pick.vehicle) openVehicle(S.pick.vehicle);
  else $('#search').focus();
}

// ------------------------------------------------------------------ Launch: the mission's options (type, title, file name, difficulty)
function openLaunchView() {
  renderMissionDialog();
  renderLaunch();
  if (!S.difficulty) getData('difficulty.json').catch(() => ({})).then(d => { S.difficulty = d; if (!$('#view-launch').classList.contains('hidden')) renderMissionDialog(); });
}

function renderMissionDialog() {
  const v = pickedVehicle(), o = missionOpts();
  const vid = v?.id || S.cfg?.vehicle || '';
  $('#missionDlgBody').innerHTML = `<h4>${esc(t('mission.this'))}</h4><p class="hint">${esc(t('mission.thisHint'))}</p>
    <div class="field"><label>${esc(t('adv.title'))}</label><input type="text" data-mo="title" value="${esc(o.title)}" placeholder="${esc(autoMissionTitle())}"></div>
    <div class="field"><label>${esc(t('adv.fileName'))}</label><input type="text" data-mo="fileName" value="${esc(o.fileName)}" placeholder="wtftd_${esc(vid || '…')}"></div>
    <div class="field"><label>${esc(t('adv.description'))}</label><textarea data-mo="description" rows="3" maxlength="1000" placeholder="${esc(t('adv.descriptionHint'))}">${esc(o.description)}</textarea></div>
    <h4>${esc(t('mission.every'))}</h4><p class="hint">${esc(t('mission.everyHint'))}</p>
    <div class="field"><label>${esc(t('adv.missionType'))}</label>
      <select data-mo="missionType">${['singleMission', 'testFlight'].map(m => `<option value="${m}"${o.missionType === m ? ' selected' : ''}>${esc(t('adv.missionType.' + m))}</option>`).join('')}</select></div>
    ${difficultyHTML(v)}`;
}

// the mission's own difficulty: the game's preset for the kind of vehicle (data/difficulty.json), each setting changeable
const DIFFS = ['arcade', 'realistic', 'hardcore'];
const diffPreset = v => S.difficulty?.presets?.[{ armada: 'air', ships: 'ship' }[blockFor(v?.c || 'air')] || 'tank']?.[S.mission.difficulty];

function difficultyHTML(v) {
  if (!S.difficulty?.options?.length) return '';  // data built before the game's presets were read
  const d = S.mission.difficulty, preset = diffPreset(v), own = S.mission.diffSet?.[d] || {};
  const pick = `<div class="field"><label>${esc(I18N.diff('title'))}</label><select data-mdiff-pick><option value="">${esc(t('mission.diffInGame'))}</option>${
    DIFFS.map(x => `<option value="${x}"${x === d ? ' selected' : ''}>${esc(I18N.diff(x))}</option>`).join('')}</select></div>`;
  if (!preset) return pick;
  const val = k => own[k] ?? preset[k], name = k => esc(I18N.diff(k)) + (k in own ? ' ●' : '');
  const lists = S.difficulty.options.filter(o => o.n).map(o => `<div class="shell-pick part"><label>${name(o.k)}</label><select data-mdiff="${o.k}">${
    Array.from({ length: o.n }, (_, i) => `<option value="${i}"${+val(o.k) === i ? ' selected' : ''}>${esc(I18N.diff(`${o.k}.${i}`))}</option>`).join('')}</select></div>`).join('');
  const switches = S.difficulty.options.filter(o => !o.n).map(o => `<label class="switch"><input type="checkbox" data-mdiff="${o.k}"${val(o.k) ? ' checked' : ''}><span class="sw"></span><span>${name(o.k)}</span></label>`).join('');
  const reset = Object.keys(own).length ? `<button class="btn btn-ghost btn-sm" data-mdiff-reset>${icon('refresh', 'ic-sm')}${esc(I18N.diff('reset'))}</button>` : '';
  return `${pick}<p class="hint">${esc(t('mission.diffHint'))}</p>${lists}<div class="mod-switches">${switches}</div>${reset}`;
}

function onDifficultyInput(e) {
  const el = e.target, d = S.mission.difficulty;
  if (el.matches('[data-mdiff-reset], [data-mdiff-reset] *')) delete S.mission.diffSet?.[d];
  else if (e.type !== 'change') return false;
  else if (el.matches('[data-mdiff-pick]')) S.mission.difficulty = el.value;
  else if (el.dataset.mdiff) {
    const k = el.dataset.mdiff, preset = diffPreset(pickedVehicle());
    if (!preset) return true;
    // a switch keeps the preset's type: some on/off settings are 0/1 in the game's files
    const v = el.type === 'checkbox' ? (typeof preset[k] === 'number' ? +el.checked : el.checked) : +el.value;
    const own = ((S.mission.diffSet ||= {})[d] ||= {});
    if (v === preset[k]) delete own[k]; else own[k] = v;
  } else return false;
  saveMission();
  renderMissionDialog();
  renderLaunch();  // the options' summary and the created card
  return true;
}

function onMissionInput(e) {
  if (onDifficultyInput(e)) return;
  const key = e.target.dataset.mo;
  if (!key) return;
  if (S.mission.key !== missionKey()) Object.assign(S.mission, { title: '', fileName: '', description: '', key: missionKey() });
  S.mission[key] = e.target.value.trim();  // a file name as typed: the server makes it plain (mission.safe_name), "Тигр" apart from "虎式"
  saveMission();
  renderLaunch();
}

// ------------------------------------------------------------------ map thumbnails (the game's tactical map)
async function thumbUrl(level) {
  if (MP.thumbs.has(level)) return MP.thumbs.get(level);
  // the small copy of the map (the full one is 4096 px: the editor only)
  const p = api('level-map/' + encodeURIComponent(level)).then(m => m?.layers?.[0]?.thumb || m?.layers?.[0]?.url || null).catch(() => null);
  MP.thumbs.set(level, p);
  return p;
}

// two at a time: a map not decoded yet takes 1-8 s (one after the other on the server), and the browser asks
// only 6 things at a time from WTFTD: the maps tab would hold up every other picture (the Weapons tab's icons…)
const THUMB_JOBS = { queue: [], busy: 0, max: 2 };
function nextThumb() {
  while (THUMB_JOBS.busy < THUMB_JOBS.max && THUMB_JOBS.queue.length) {
    const el = THUMB_JOBS.queue.shift();
    if (!el.isConnected) continue;
    if (!el.offsetParent) { MP.observer.observe(el); continue; }  // its tab was left: when it shows again
    THUMB_JOBS.busy++;
    thumbUrl(el.dataset.level).then(url => new Promise(done => {
      if (!url) { el.classList.add('none'); return done(); }
      const img = new Image();
      img.onload = img.onerror = () => { el.style.backgroundImage = `url("${url}")`; done(); };
      img.src = url;
    })).finally(() => { THUMB_JOBS.busy--; nextThumb(); });
  }
}

function observeThumbs(root) {
  const els = $$('[data-level]:not([data-thumb])', root);
  if (!els.length) return;
  if (!MP.observer) {
    MP.observer = new IntersectionObserver(entries => {
      for (const en of entries) {
        if (!en.isIntersecting) continue;
        MP.observer.unobserve(en.target);
        THUMB_JOBS.queue.push(en.target);
      }
      nextThumb();
    }, { rootMargin: '200px' });
  }
  for (const el of els) { el.dataset.thumb = '1'; MP.observer.observe(el); }
}

// ------------------------------------------------------------------ maps tab
function mapsShown() {
  const v = pickedVehicle();
  if (MP.kind === 'fit' && !v) MP.kind = '';
  const q = norm(MP.q || '');
  const shown = s => (MP.kind === 'fit' ? scenarioFits(s, v) : !MP.kind || s.kind === MP.kind || (MP.kind === 'heli' && s.kind === 'ucav'))
    && (!q || norm(I18N.map(s.map) + ' ' + s.map + ' ' + scenarioName(s)).includes(q));
  const byMap = new Map();
  for (const s of S.scenarios) if (shown(s)) (byMap.get(s.map) || byMap.set(s.map, []).get(s.map)).push(s);
  const fits = list => list.some(s => scenarioFits(s, v));
  return [...byMap.entries()].sort((a, b) => (fits(b[1]) - fits(a[1])) || mapName(a[0], a[1]).localeCompare(mapName(b[0], b[1])));
}

const kindIcon = k => icon(CAT_ICON[k === 'ucav' ? 'heli' : k] || 'map', 'ic-sm');
const editCount = sid => (S.cfg?.edits?.sid === sid ? editsCount(S.cfg.edits) : 0);

// the panel's row order, also the one a tile click chooses by: fits the vehicle, the game's test drives before free maps, then layout, then side
const variantOrder = v => (a, b) => scenarioFits(b, v) - scenarioFits(a, v) || !!a.free - !!b.free
  || (a.battle?.layout || 0) - (b.battle?.layout || 0) || (a.battle?.side || '').localeCompare(b.battle?.side || '');

// the variant a tile click chooses: the chosen one when it is on this map, else the first installed in the panel's order
function bestScenario(map) {
  const levels = new Set(S.status.levels || []);
  return S.scenarios.find(s => s.id === S.pick.scenario && s.map === map)
    || S.scenarios.filter(s => s.map === map).sort(variantOrder(pickedVehicle())).find(s => !levels.size || levels.has(s.map));
}

// the kind that holds a map: the game's test drives, its battle layouts, or its other maps
// a map whose layouts are all Air RB / air duel ones has its own tab (issue #35); a tank map with one stays in battles
const mapSec = list => (list.some(s => !s.free) ? 'official' : list.some(s => s.battle) ? (list.every(s => !s.battle || s.battle.mode) ? 'airBattles' : 'battles') : 'others');

// a tile click chooses the map (try-map-launch 2.5); a chosen saved map on it keeps its edits and settings
async function chooseMap(map) {
  MP.map = map;
  const s = bestScenario(map);
  if (!s || s.id === S.pick.scenario) renderMapDialog();
  else await setupForScenario(s.id);
  if (matchMedia('(max-width: 1100px)').matches) $('#mapSide').scrollIntoView({ block: 'start' });  // one column: the panel above the grid
}

// the Create my map tile (2.7): the editor on the chosen game variant; a saved map goes back to its base variant first
async function createMyMap() {
  const s = pickedScenario();  // a saved map's base variant too (S.pick.scenario is its sid)
  if (s) { if (await setupForScenario(s.id)) openEditor(); return; }
  MP.sec = 'official';
  MP.secTouched = true;
  renderMaps();
  toast({ title: t('maps.createHow') });
}

// the map settings in one line: the values that are not the scenario's
function mapSetSum() {
  const m = S.map;
  return [m.environment && t('env.' + m.environment), m.weather && t('weather.' + m.weather),
    m.enemies && t('mapset.sumEnemies', { v: t('mapset.enemies.' + m.enemies) })].filter(Boolean).join(' · ') || t('maps.unitsScenario');
}

function renderMaps() {
  const v = pickedVehicle(), maps = mapsShown(), q = norm(MP.q || '');
  const bySec = { official: [], battles: [], airBattles: [], others: [] };
  for (const e of maps) bySec[mapSec(e[1])].push(e);
  const shownIds = new Set(maps.flatMap(([, list]) => list.map(s => s.id)));
  const mine = (S.variants || []).filter(sv => S.scenarios.some(s => s.id === sv.sid) && (shownIds.has(sv.sid) || (q && norm(sv.name).includes(q))));
  const count = k => (k === 'mine' ? mine : bySec[k]).length;
  $('#mapSecs').innerHTML = ['official', 'battles', 'airBattles', 'others', 'mine'].map(k => `<button class="${MP.sec === k ? 'active' : ''}" data-v="${k}">${esc(t(k === 'mine' ? 'nav.myMaps' : 'maps.' + k))}${
    k === 'battles' || k === 'airBattles' || k === 'others' ? ` <span class="tagx">${esc(t('badge.beta'))}</span>` : ''}<span class="tab-count">${count(k)}</span></button>`).join('');
  const types = `<label class="mp-type">${esc(t('maps.kindLabel'))}<select data-mkind><option value="">${esc(t('maps.allTypes'))}</option>${
    MAP_KINDS.map(k => `<option value="${k}"${MP.kind === k ? ' selected' : ''}>${esc(t('kind.' + k))}</option>`).join('')}</select></label>`;
  $('#mapKinds').innerHTML = (v ? `<label class="switch"><input type="checkbox" data-mkind="fit"${MP.kind === 'fit' ? ' checked' : ''}><span class="sw"></span><span>${esc(t('maps.fit', { vehicle: I18N.unit(v.id) }))}</span></label>` : '')
    + (MP.kind === 'fit' ? '' : types);
  $('#mapKindHint').textContent = MP.sec === 'mine' ? t('maps.mineHint', { where: where('mymaps') }) : t('maps.' + MP.sec + 'Hint');
  const tile = ([map, list]) => {
    const picked = list.find(s => s.id === S.pick.scenario);
    const kinds = [...new Set(list.map(s => (s.kind === 'ucav' ? 'heli' : s.kind)))];
    return `<button class="mp-tile${picked ? ' active' : ''}" data-mmap="${esc(map)}" title="${esc(t('maps.chooseTile', { name: mapName(map, list) }))}">
      <span class="mp-thumb" data-level="${esc(map)}"><span class="mp-name">${esc(mapName(map, list))}</span></span>
      <span class="mp-foot"><span class="mp-kinds">${kinds.map(k => `<span title="${esc(t('kind.' + k))}">${kindIcon(k)}</span>`).join('')}</span>
        <span class="muted">${esc(list.length === 1 ? t('maps.variant') : t('maps.variants', { n: list.length }))}</span>
        ${picked ? `<span class="chip">${icon('check', 'ic-sm')}${esc(t('kind.' + picked.kind))}</span>` : ''}</span>
    </button>`;
  };
  const savedTile = sv => {
    const s = S.scenarios.find(x => x.id === sv.sid), picked = S.pick.variant === sv.id;
    return `<button class="mp-tile${picked ? ' active' : ''}" data-mvtile="${esc(sv.id)}" title="${esc(t('maps.chooseTile', { name: sv.name }))}">
      <span class="mp-thumb" data-level="${esc(s.map)}"><span class="mp-name">${icon('star', 'ic-sm')} ${esc(sv.name)}</span></span>
      <span class="mp-foot"><span class="muted">${esc(t('variant.of', { name: scenarioName(s) }) + ' · ' + t('editor.changes', { n: editsCount(sv.edits) }))}</span>
        ${sv.imported ? `<span class="chip">${esc(t('library.imported'))}</span>` : ''}${picked ? `<span class="chip">${icon('check', 'ic-sm')}${esc(t('kind.' + s.kind))}</span>` : ''}</span>
    </button>`;
  };
  const ps = pickedScenario();
  const create = `<button class="mp-tile create" data-mcreate>${icon('map')}<b>${esc(t('maps.create'))}</b>
    <span class="muted">${esc(ps ? t('maps.createFrom', { name: scenarioName(ps) }) : t('maps.createPick'))}</span></button>`;
  const list = MP.sec === 'mine' ? mine : bySec[MP.sec];
  const fix = (text, what, label) => `<div class="empty">${icon('search', 'ic-xl')}<p>${esc(text)}</p><button class="btn" data-mfix="${what}">${esc(t(label))}</button></div>`;
  const empty = list.length ? '' : MP.sec === 'mine' && !S.variants?.length ? `<p class="hint">${esc(t('mymaps.empty'))}</p>`
    : q ? fix(t('maps.none'), 'search', 'maps.clearSearch')
      : MP.kind ? fix(t('maps.noneFit', { vehicle: MP.kind === 'fit' ? I18N.unit(v.id) : t('kind.' + MP.kind) }), 'fit', 'maps.showAllTypes') : '';
  $('#mapGrid').innerHTML = empty + (MP.sec === 'mine' ? `<div class="mp-grid">${mine.map(savedTile).join('')}${create}</div>`
    : list.length ? `<div class="mp-grid">${list.map(tile).join('')}</div>` : '');
  observeThumbs($('#mapGrid'));
  renderMapDialog();
}

// a map shown in the panel without choosing it (My battles' map link, My library's Open; foundation 2.5)
async function openMapDialog(map) {
  if ($('#view-maps').classList.contains('hidden')) await goStep('maps');
  MP.map = map;  // after the step's open hook, which puts back the chosen map
  renderMapDialog();
  $('#mapSide').scrollIntoView({ block: 'nearest' });
}

// the map panel: the shown map's variants as radio rows, then its settings, its units and routes, and how it is kept
function renderMapDialog() {
  const map = MP.map;
  if (!map) { $('#mapDlgName').textContent = ''; $('#mapDlgBody').innerHTML = `<p class="hint">${esc(t('maps.panelEmpty'))}</p>`; return; }
  const v = pickedVehicle();
  const levels = new Set(S.status.levels || []);
  const missing = levels.size > 0 && !levels.has(map);
  const chosen = S.scenarios.find(s => s.id === S.pick.scenario && s.map === map);
  const list = (mapsShown().find(([m]) => m === map)?.[1] || S.scenarios.filter(s => s.map === map)).slice();
  if (chosen && !list.includes(chosen)) list.push(chosen);  // a filter never hides the mission's own variant
  list.sort(variantOrder(v));
  $('#mapDlgName').textContent = mapName(map, list);
  const radio = on => `role="radio" aria-checked="${on}"${missing ? ' aria-disabled="true"' : ''}`;
  const unsaved = sv => !sameEdits(S.cfg?.edits, sv.edits) || !sameEdits(S.map, Object.assign(mapDefaults(), sv.map || {}));
  const row = s => {
    const off = v && !scenarioFits(s, v);
    const picked = S.pick.scenario === s.id && !S.pick.variant;
    const chips = [
      ...s.tags.filter(x => x !== 'heli' && x !== 'ucav' && x !== 'destroyer' && x !== 'battle').map(x => `<span class="chip info">${esc(I18N.tOr('tag.' + x, x))}</span>`),
      s.nation ? `<span class="chip">${flagHTML(s.nation, 'flag')} ${esc(t('scenario.targets', { nation: nationName(s.nation) }))}</span>` : '',
      `<span class="chip dim">${esc(t('scenario.start.' + s.start))}</span>`,
      s.battle ? `<span class="chip info" title="${esc(t(s.battle.mode ? 'maps.airBattlesHint' : 'maps.battlesHint'))}">${esc(t(s.battle.mode ? 'maps.airSide' : 'maps.battleSide', { side: s.battle.side.toUpperCase() }))}${s.battle.layout > 1 ? ' · ' + esc(t('maps.layout', { n: s.battle.layout })) : ''}</span>`
        : s.free ? `<span class="chip info" title="${esc(t('maps.othersHint'))}">${esc(t('maps.bare'))}</span>` : '',
      off ? `<span class="chip warn">${esc(t('pick.mismatch'))}</span>` : '',
      missing ? `<span class="chip warn">${esc(t('scenario.notInstalled'))}</span>` : '',
    ].join('');
    return `<button type="button" class="mv-row${picked ? ' active' : ''}${off ? ' off' : ''}${missing ? ' disabled' : ''}" data-mpick="${esc(s.id)}" ${radio(picked)}>
      <span class="mv-main"><span class="mp-kind">${kindIcon(s.kind)}${esc(t('kind.' + s.kind))}${s.title ? ` · ${esc(t(s.title))}` : ''}</span>
        <span class="chips">${chips}</span></span></button>${(S.variants || []).filter(x => x.sid === s.id).map(x => savedRow(x, s)).join('')}`;
  };
  const savedRow = (sv, s) => {
    const picked = S.pick.variant === sv.id;
    return `<button type="button" class="mv-row mv-saved${picked ? ' active' : ''}${missing ? ' disabled' : ''}" data-mvar="${esc(sv.id)}" ${radio(picked)}>
      <span class="mv-main"><span class="mp-kind">${icon('star', 'ic-sm')}${esc(sv.name)}</span>
        <span class="chips"><span class="chip dim">${esc(t('variant.of', { name: scenarioName(s) }))}</span><span class="chip">${esc(t('editor.changes', { n: editsCount(sv.edits) }))}</span>${picked && unsaved(sv) ? `<span class="chip warn">${esc(t('variant.modified'))}</span>` : ''}</span></span></button>`;
  };
  let more = `<p class="hint">${esc(t('mapset.pickFirst'))}</p>`;
  if (chosen) {
    const sv = savedVariant(), n = editCount(chosen.id), e = S.cfg?.edits;
    // unsaved edits of another scenario, which opening the editor here replaces (2.8)
    const away = editsCount(e) && e.sid !== chosen.id && !(S.variants || []).some(x => x.sid === e.sid && sameEdits(x.edits, e)) && S.scenarios.find(x => x.id === e.sid);
    const changed = sv ? unsaved(sv) : n > 0 || !sameEdits(S.map, mapDefaults());
    const save = sv ? `<button class="btn btn-sm" data-mvsave="${esc(sv.id)}"${changed ? '' : ' disabled'}>${icon('save', 'ic-sm')}<span>${esc(t('variant.update'))}</span></button>
        <button class="btn btn-sm" data-mvren="${esc(sv.id)}">${esc(t('action.rename'))}</button>
        ${sv.imported ? '' : `<button class="btn btn-sm btn-danger" data-mvdel="${esc(sv.id)}">${icon('trash', 'ic-sm')}<span>${esc(t('action.delete'))}</span></button>`}`
      : `<button class="btn btn-sm" data-msave="${esc(chosen.id)}" title="${esc(t('action.saveTo', { name: t('nav.myMaps') }))}"${changed ? '' : ' disabled'}>${icon('save', 'ic-sm')}<span>${esc(t('action.saveLibrary'))}</span></button>`;
    more = `${mapSettingsHTML(chosen)}
      <div class="mp-sec"><div class="mp-sec-head"><span class="opt-group-title">${esc(t('maps.units'))}</span><span class="muted">${esc(n ? t('editor.changes', { n }) : t('maps.unitsScenario'))}</span></div>
        <button class="btn btn-sm" ${sv ? `data-mvedit="${esc(sv.id)}"` : `data-medit="${esc(chosen.id)}"`}${missing ? ' disabled' : ''}>${icon('map', 'ic-sm')}<span>${esc(t('maps.edit'))}</span></button>
        ${away ? `<p class="mp-warn">${esc(t('maps.editsElsewhere', { name: scenarioName(away) }))} <button class="btn btn-sm" data-mpick="${esc(away.id)}">${esc(t('maps.backTo', { name: scenarioName(away) }))}</button></p>` : ''}</div>
      <div class="mp-sec">${sv && !changed ? `<span class="chip ok">${esc(t('maps.savedIn', { name: t('nav.myMaps') }))}</span>` : changed ? `<span class="chip warn">${esc(t('variant.modified'))}</span>` : ''}
        <div class="row gap">${save}</div>${changed ? '' : `<p class="hint">${esc(t(sv ? 'variant.noChange' : 'maps.nothingToSave'))}</p>`}</div>`;
  }
  $('#mapDlgBody').innerHTML = `<div class="mv-thumb" data-level="${esc(map)}"></div>
    ${S.pick.scenario && !chosen ? `<p class="hint">${esc(t('maps.viewOnly'))}</p>` : ''}
    <div class="opt-group-title">${esc(t('maps.variantTitle'))}</div>
    <div class="mv-list" role="radiogroup" aria-label="${esc(t('maps.variantTitle'))}">${list.map(row).join('')}</div>
    ${more}`;
  observeThumbs($('#mapDlgBody'));
}

// ------------------------------------------------------------------ map settings (time, weather, enemies): one set for every map (decisions TM Q2)
function mapSettingsHTML(s) {
  const m = S.map;
  const seg = (key, values, cur, label) => `<div class="seg seg-wrap" data-mset="${key}">${values.map(x => `<button class="${cur === x ? 'active' : ''}" data-v="${x}">${esc(label(x))}</button>`).join('')}</div>`;
  return `<details class="step" data-mfold="set"${MP.setOpen ? ' open' : ''}><summary class="step-head"><span class="step-title">${esc(t('mapset.title'))}</span>
    <span class="step-sum">${esc(mapSetSum())}</span>${icon('chev', 'step-chev')}</summary><div class="step-body">
    <p class="hint">${esc(t('mapset.hint'))}</p>
    <div class="field"><label>${esc(t('mapset.enemies'))}</label><div class="seg" data-mset="enemies">${['', 'passive', 'hostile'].map(x =>
      `<button class="${m.enemies === x ? 'active' : ''}" data-v="${x}">${esc(t('mapset.enemies.' + (x || 'scenario')))}</button>`).join('')}</div></div>
    <div class="field"><label>${esc(t('cond.time'))}</label>
      <select data-mset-env><option value="">${esc(t('cond.keep'))}</option>${ENVS.map(x => `<option value="${x}"${m.environment === x ? ' selected' : ''}>${esc(t('env.' + x))}</option>`).join('')}</select></div>
    <div class="field"><label>${esc(t('cond.weather'))}</label>
      <select data-mset-weather><option value="">${esc(t('cond.keep'))}</option>${WEATHERS.map(w => `<option value="${w}"${m.weather === w ? ' selected' : ''}>${esc(t('weather.' + w))}</option>`).join('')}</select></div>
    ${s?.battle && s.kind === 'ground' ? `<div class="field"><label>${esc(t('mapset.ticketLoss'))}</label>${seg('ticketLoss', ['', 'slow', 'vslow', 'none'], m.ticketLoss || '', x => t('mapset.ticketLoss.' + (x || 'game')))}
      <small class="muted">${esc(t('mapset.ticketLossHint'))}</small></div>
    <div class="field"><label>${esc(t('mapset.aiRoutes'))}</label>${seg('aiRoutes', ['', 'game'], m.aiRoutes || '', x => t('mapset.aiRoutes.' + (x || 'drawn')))}
      <small class="muted">${esc(t('mapset.aiRoutesHint'))}</small></div>` : ''}
  </div></details>`;
}

function onMapSettings(e) {
  const b = e.target.closest('[data-mset] [data-v]');
  if (!b) return false;
  const key = b.closest('[data-mset]').dataset.mset;
  S.map[key] = b.dataset.v;
  saveMap();
  renderMapDialog();
  renderLaunch();
  return true;
}

// the setup the map editor works on: the picked vehicle's, else a bare one (its edits follow the vehicle picked next)
async function setupForScenario(sid, variantId = '') {
  await toPicked();
  const v = pickedVehicle();
  const s = S.scenarios.find(x => x.id === sid);
  if (S.cfg) {
    // keep it
  } else if (v) {
    S.cfg = await pickedCfg(v);
    if (!S.cfg) return false;
  } else {
    S.cfg = { vehicle: '', block: s?.block || 'armada', altitude: 1500, scenario: sid, edits: S.cfg?.edits };
  }
  pickScenario(sid, variantId);
  return true;
}

function openMapsView() {
  const v = pickedVehicle();
  if (MP.kind === '' && v && !MP.touched) MP.kind = 'fit';
  MP.map = pickedScenario()?.map || MP.map;  // the panel shows the mission's map
  // the kind that holds the chosen map, as its tile is sorted (the filters' list of it), until a kind is picked by hand
  if (!MP.secTouched) MP.sec = S.pick.variant ? 'mine' : pickedScenario() ? mapSec(mapsShown().find(([m]) => m === MP.map)?.[1] || S.scenarios.filter(s => s.map === MP.map)) : 'official';
  renderMaps();
}

function bindMaps() {
  if (!S.pick) S.pick = { vehicle: '', scenario: '' };
  $('#view-drive').addEventListener('click', onPickbarClick);
  $('#missionDlgBody').addEventListener('change', onMissionInput);
  $('#missionDlgBody').addEventListener('click', onDifficultyInput);
  $('#missionDlgBody').addEventListener('input', e => { if (e.target.dataset.mo !== 'missionType') onMissionInput(e); });
  $('#mapSecs').addEventListener('click', e => {
    const b = e.target.closest('[data-v]');
    if (!b) return;
    MP.sec = b.dataset.v;
    MP.secTouched = true;
    renderMaps();
  });
  $('#mapKinds').addEventListener('change', e => {
    const el = e.target.closest('[data-mkind]');
    if (!el) return;
    MP.kind = el.type === 'checkbox' ? (el.checked ? 'fit' : '') : el.value;
    MP.touched = true;
    renderMaps();
  });
  $('#mapSearch').addEventListener('input', debounce(e => { MP.q = e.target.value; renderMaps(); }, 150));
  $('#mapGrid').addEventListener('click', async e => {
    const b = e.target.closest('[data-mmap], [data-mvtile], [data-mcreate], [data-mfix]');
    if (!b) return;
    if (b.dataset.mmap) return chooseMap(b.dataset.mmap);
    if (b.dataset.mvtile) {
      const sv = (S.variants || []).find(x => x.id === b.dataset.mvtile);
      if (!sv || !(await setupForScenario(sv.sid, sv.id))) return;
      MP.map = S.scenarios.find(x => x.id === sv.sid)?.map;
      renderMapDialog();
      if (matchMedia('(max-width: 1100px)').matches) $('#mapSide').scrollIntoView({ block: 'start' });
      return;
    }
    if (b.hasAttribute('data-mcreate')) return createMyMap();
    if (b.dataset.mfix === 'search') { $('#mapSearch').value = ''; MP.q = ''; } else { MP.kind = ''; MP.touched = true; }
    renderMaps();
  });
  $('#mapDlgBody').addEventListener('click', async e => {
    if (onMapSettings(e)) return;
    if (await onVariantClick(e)) return;
    const edit = e.target.closest('[data-medit]');
    if (edit) {
      if (edit.disabled || !(await setupForScenario(edit.dataset.medit))) return;
      return openEditor();
    }
    const pick = e.target.closest('[data-mpick]');
    if (pick && !pick.closest('.disabled')) {
      MP.map = S.scenarios.find(x => x.id === pick.dataset.mpick)?.map || MP.map;  // Back to {name} may be another map
      await setupForScenario(pick.dataset.mpick);
    }
  });
  $('#mapDlgBody').addEventListener('change', e => {
    const d = e.target.dataset;
    if (d.msetWeather !== undefined) S.map.weather = e.target.value;
    else if (d.msetEnv !== undefined) S.map.environment = e.target.value;
    else return;
    saveMap();
    renderMapDialog();
    renderLaunch();
    $(d.msetWeather !== undefined ? '#mapDlgBody [data-mset-weather]' : '#mapDlgBody [data-mset-env]')?.focus();  // the panel is redrawn: keep the keyboard on the select
  });
  // the panel is drawn again at each change: the Map settings fold keeps its state (toggle does not bubble)
  $('#mapDlgBody').addEventListener('toggle', e => { if (e.target.dataset.mfold === 'set') MP.setOpen = e.target.open; }, true);
  // the map editor closes: show its changes here too
  $('#dlgEditor').addEventListener('close', () => { if (!$('#view-maps').classList.contains('hidden')) renderMaps(); renderPickbar(); });
  loadVariants().then(() => { renderPickbar(); if (!$('#view-maps').classList.contains('hidden')) renderMaps(); });
  renderPickbar();
}

// saved variants: save the current edits under a name, choose, edit, update, rename, delete
async function onVariantClick(e) {
  const b = e.target.closest('[data-msave], [data-mvsave], [data-mvren], [data-mvdel], [data-mvedit], [data-mvar]');
  if (!b || b.disabled || b.closest('.disabled')) return false;
  const byId = id => (S.variants || []).find(x => x.id === id);
  const saved = sv => toast({ title: t('action.saved', { name: t('nav.myMaps'), item: sv.name }),
    actions: [{ label: t('action.openTab', { name: t('nav.myMaps') }), run: () => showView('mymaps') }] });
  if (b.dataset.msave) {
    const s = S.scenarios.find(x => x.id === b.dataset.msave);
    const n = (S.variants || []).filter(x => x.sid === s.id).length + 1;
    const name = await promptText(t('variant.saveTitle'), `${scenarioName(s)} ${n}`);
    if (!name) return true;
    const sv = { id: 'v' + Date.now().toString(36), name: name.slice(0, 80), sid: s.id, edits: clone(S.cfg?.edits || null), map: clone(S.map) };
    (S.variants ||= []).push(sv);
    await persistVariants();
    pickScenario(s.id, sv.id);
    saved(sv);
    return true;
  }
  if (b.dataset.mvsave) {
    const sv = byId(b.dataset.mvsave);
    if (sv) { sv.edits = clone(S.cfg?.edits || null); sv.map = clone(S.map); await persistVariants(); renderMaps(); saved(sv); }
    return true;
  }
  if (b.dataset.mvren) {
    const sv = byId(b.dataset.mvren);
    const name = sv && await promptText(t('action.rename'), sv.name, t('action.rename'));
    if (name) { sv.name = name.slice(0, 80); await persistVariants(); renderPickbar(); renderMaps(); }
    return true;
  }
  if (b.dataset.mvdel) {
    const sv = byId(b.dataset.mvdel);
    if (!sv) return true;
    const back = takeOut(() => S.variants, sv);
    if (S.pick.variant === sv.id) { S.pick.variant = ''; savePick(); }
    await persistVariants();
    renderPickbar(); renderMaps();
    undoToast({ title: t('action.deleted', { name: sv.name }), undo: async () => { back(); await persistVariants(); renderMaps(); } });
    return true;
  }
  const sv = byId(b.dataset.mvedit || b.dataset.mvar);
  if (!sv || !(await setupForScenario(sv.sid, sv.id))) return true;
  if (b.dataset.mvedit) openEditor();
  return true;
}
