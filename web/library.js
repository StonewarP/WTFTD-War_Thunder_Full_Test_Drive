/* WTFTD - your library: My maps (saved map variants), My setups (saved vehicle setups), My missions
   (saved vehicle + map combos, and the mission files created in the game). Everything can be shared:
   a code / .wtftd file says what it holds (kind: vehicle, map, mission) and is imported into its list. */
'use strict';

S.combos = [];

// a vehicle's own setup: what a saved vehicle keeps (no map, map settings or mission options)
function vehicleOnly(c) {
  const { _autoTitle, scenario, edits, targets, environment, weather, heading, title, fileName, description, missionType, ...cfg } = c || {};
  cfg.cheats = { ...(c?.cheats || {}) };
  delete cfg.cheats.passiveEnemies;
  delete cfg.cheats.hostileEnemies;
  return cfg;
}

// map settings held by a full setup (a mission's, or an old shared one)
function mapSettingsOf(cfg) {
  const ch = cfg?.cheats || {};
  return {
    environment: cfg?.environment || '', weather: cfg?.weather || '',
    enemies: ch.hostileEnemies ? 'hostile' : ch.passiveEnemies ? 'passive' : '', heading: cfg?.heading == null ? '' : cfg.heading,
  };
}

async function vehicleDetails(id) {
  let d = S.details.get(id);
  if (!d) {
    try { d = await api('vehicle/' + encodeURIComponent(id)); S.details.set(id, d); }
    catch (e) { toastErr(e); return null; }
  }
  return d;
}

const newId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 5);
const listDate = ms => (ms ? new Date(ms).toLocaleDateString(I18N.code) : '');

// the item out of its list; the returned function puts it back where it was (get: the live array, it can be replaced meanwhile)
function takeOut(get, item) {
  const i = get().indexOf(item);
  if (i >= 0) get().splice(i, 1);
  return () => { const l = get(); if (!l.includes(item)) l.splice(Math.min(i, l.length), 0, item); };
}

// one row anatomy for every list: worded buttons, always in the order Choose, Create mission, Rename, Share, Delete
const libBtn = (attr, id, key, { ic = '', cls = '', off = false } = {}) =>
  `<button class="btn btn-sm${cls}" ${attr}="${esc(id)}"${off ? ' disabled' : ''}>${ic ? icon(ic, 'ic-sm') : ''}<span>${esc(t(key))}</span></button>`;
const libDelete = (attr, id) => libBtn(attr, id, 'action.delete', { ic: 'trash', cls: ' btn-danger' });
const libChip = (kind, key, ic = '') => `<span class="chip ${kind}">${ic ? icon(ic, 'ic-sm') : ''}${esc(t(key))}</span>`;
const libChips = (x, known) => (x.imported ? libChip('info', 'library.imported') : '') + (known ? '' : libChip('warn', 'library.unknown'));
const libEmpty = (ic, text, go, label) => `<div class="empty">${icon(ic, 'ic-xl')}<p>${esc(text)}</p><button class="btn" data-libgo="${go}">${esc(t(label))}</button></div>`;
const libHelp = (view, text) => { $(`#view-${view} .help p`).textContent = text; };  // it names places: filled here, not by data-i18n

// ------------------------------------------------------------------ My setups
// the setups listed: the sidebar's filters apply here too, hidden vehicles kept (saved on purpose)
const setupsShown = () => { const pass = vehicleFilter({ hidden: true }); return S.setups.filter(s => { const v = S.byId.get(s.vehicle); return !v || pass(v); }); };

function renderSetups() {
  const el = $('#setupList'), chips = $('#setupChips');
  libHelp('setups', t('setups.help', { prepare: where('prepare') }));
  $('#setupCount').textContent = S.setups.length || '';
  const shown = setupsShown();
  renderFilterChips(chips);
  if (shown.length < S.setups.length) {
    chips.insertAdjacentHTML('afterbegin', `<span class="muted">${esc(t('library.showing', { shown: shown.length, n: S.setups.length }))}</span>`);
    chips.insertAdjacentHTML('beforeend', `<span class="muted">${esc(t('library.sameFilters', { where: where('vehicles') }))}</span>`);
  }
  if (!S.setups.length) { el.innerHTML = libEmpty('save', t('setups.empty'), 'vehicles', 'library.toPrepare'); return; }
  if (!shown.length) { el.innerHTML = libEmpty('search', t('setups.noMatch', { n: S.setups.length }), 'clear', 'action.clearFilters'); return; }
  el.innerHTML = shown.map(s => {
    const v = S.byId.get(s.vehicle);
    return `<div class="list-item">${listThumb(s.vehicle)}
      <div class="list-main"><div class="list-title">${v ? flagHTML(v.n) : ''}<span>${esc(s.name)}</span>${S.pick.vehicle === s.vehicle ? libChip('ok', 'library.vehicleChosen', 'check') : ''}${libChips(s, v)}</div>
        <div class="list-sub">${esc(v ? I18N.unit(v.id) : s.vehicle)} · ${listDate(s.created)}</div></div>
      <div class="list-actions">${libBtn('data-vchoose', s.id, 'maps.choose', { off: !v })}
        ${libBtn('data-vshare', s.id, 'share.button', { ic: 'share' })}
        ${libDelete('data-vdel', s.id)}</div></div>`;
  }).join('');
}

// a saved setup back into Test drive: it becomes its vehicle's setup, shown on Prepare
async function chooseVehicleSetup(st) {
  const v = S.byId.get(st.vehicle);
  const d = v && await vehicleDetails(v.id);
  if (!d) return;
  const cfg = normalizeCfg(v, d, vehicleOnly(st.cfg));
  const ps = pickedScenario();
  if (ps && scenarioFits(ps, v)) cfg.scenario = ps.id;
  cfg.edits = S.cfg ? S.cfg.edits : null;
  S.cfgs.set(v.id, cfg);
  if (S.cfg?.vehicle === v.id) S.cfg = cfg;
  await goStep('prepare', { vehicle: v.id });
}

function onSetupListClick(e) {
  const b = e.target.closest('button');
  if (!b) return;
  const st = S.setups.find(x => x.id === (b.dataset.vchoose || b.dataset.vshare || b.dataset.vdel));
  if (!st) return;
  if (b.dataset.vchoose) chooseVehicleSetup(st);
  else if (b.dataset.vshare) openShareObj(shareVehicle(st.cfg, st.vehicle, st.name), st.name);
  else if (b.dataset.vdel) {
    const back = takeOut(() => S.setups, st);
    persistSetups();
    undoToast({ title: t('action.deleted', { name: st.name }), undo: () => { back(); persistSetups(); } });
  }
}

// ------------------------------------------------------------------ My maps (saved variants)
function renderMyMaps() {
  const el = $('#myMapList');
  const list = S.variants || [];
  libHelp('mymaps', t('mymaps.help', { map: where('maps') }));
  $('#myMapCount').textContent = list.length || '';
  if (!list.length) { el.innerHTML = libEmpty('map', t('mymaps.empty'), 'maps', 'library.toMap'); return; }
  el.innerHTML = list.map(sv => {
    const s = S.scenarios.find(x => x.id === sv.sid);
    return `<div class="list-item"><div class="list-thumb"><span class="pk-map" data-level="${esc(s?.map || '')}"></span></div>
      <div class="list-main"><div class="list-title">${icon('star', 'ic-sm')} <span>${esc(sv.name)}</span>${S.pick.variant === sv.id ? libChip('ok', 'library.chosenChip', 'check') : ''}${libChips(sv, s)}</div>
        <div class="list-sub">${esc(s ? `${mapName(s.map, [s])} · ${t('kind.' + s.kind)}` : sv.sid)} · ${esc(t('editor.changes', { n: editsCount(sv.edits) }))}</div></div>
      <div class="list-actions">${libBtn('data-mchoose', sv.id, 'maps.choose', { off: !s })}
        ${libBtn('data-mren', sv.id, 'action.rename', { ic: 'edit' })}
        ${libBtn('data-mshare', sv.id, 'share.button', { ic: 'share' })}
        ${libDelete('data-mdel', sv.id)}</div></div>`;
  }).join('');
  observeThumbs(el);
}

async function onMyMapsClick(e) {
  const b = e.target.closest('button');
  if (!b) return;
  const sv = (S.variants || []).find(x => x.id === (b.dataset.mchoose || b.dataset.mren || b.dataset.mshare || b.dataset.mdel));
  if (!sv) return;
  if (b.dataset.mchoose) {
    if (!(await setupForScenario(sv.sid, sv.id))) return;
    await goStep('maps');
    openMapDialog(S.scenarios.find(x => x.id === sv.sid)?.map);
  } else if (b.dataset.mren) {
    const name = await promptText(t('action.rename'), sv.name, t('action.rename'));
    if (name) { sv.name = name.slice(0, 80); await persistVariants(); renderPickbar(); }
  } else if (b.dataset.mshare) shareOwn(sv, shareMap);
  else if (b.dataset.mdel) {
    const back = takeOut(() => S.variants, sv);
    if (S.pick.variant === sv.id) { S.pick.variant = ''; savePick(); renderPickbar(); }
    await persistVariants();
    renderMyMaps();
    undoToast({ title: t('action.deleted', { name: sv.name }), undo: async () => { back(); await persistVariants(); } });
    // shortcut: the copy goes when the Undo window ends; if WTFTD closes within those 10 s, the scenario stays in Test drive > Map until that mission is imported again and deleted
    setTimeout(() => forgetImported(sv.imported), 10500);
  }
}

// what came from a game mission is shared as that mission's file: Share says so
function shareOwn(x, make) {
  if (x.imported) toast({ title: t('share.importedNoShare') });
  else openShareObj(make(x), x.name);
}

// ------------------------------------------------------------------ My missions: saved combos + created files
async function loadCombos() {
  try { S.combos = await api('combos'); } catch { S.combos = []; }
}
async function persistCombos() {
  try { await api('combos', { combos: S.combos }); } catch (e) { toastErr(e); }
  refreshMissions();
}

// the bar's vehicle + map (its variant, edits, map settings, mission options) saved under a name
async function saveCombo() {
  const v = pickedVehicle(), s = pickedScenario();
  if (!v || !s) return toast({ title: t('combo.needBoth'), ms: 3500 });
  const c = await pickedCfg(v);
  if (!c) return;
  const sv = savedVariant();
  const o = missionOpts();
  const name = await promptText(t('combo.saveTitle'), o.title || autoTitleFor({ ...c, scenario: s.id }));
  if (!name) return;
  S.combos.unshift({
    id: newId(), name: name.slice(0, 100), vehicle: v.id, cfg: vehicleOnly(c), sid: s.id,
    variantId: sv?.id || '', variantName: sv?.name || '', edits: c.edits?.sid === s.id ? clone(c.edits) : null,
    map: clone(S.map), mission: { missionType: S.mission.missionType || '', title: o.title, fileName: o.fileName, description: o.description,
      difficulty: o.difficulty, difficultySettings: clone(o.difficultySettings || {}) }, created: Date.now(),
  });
  await persistCombos();
  toast({ title: t('action.saved', { name: t('nav.missions'), item: name }),
    actions: $('#view-missions').classList.contains('hidden') ? [{ label: t('action.openTab', { name: t('nav.missions') }), run: () => showView('missions') }] : [] });
}

// a saved mission back into the bar: vehicle setup, map, its edits and settings, mission options
async function applyCombo(cb) {
  const v = S.byId.get(cb.vehicle);
  const d = v && await vehicleDetails(v.id);
  if (!d || !S.scenarios.some(x => x.id === cb.sid)) return false;
  const cfg = normalizeCfg(v, d, { ...vehicleOnly(cb.cfg), scenario: cb.sid });
  cfg.edits = cb.edits ? clone(cb.edits) : null;
  S.cfgs.set(v.id, cfg);
  if (S.cfg) { if (S.cfg.vehicle === v.id) S.cfg = cfg; else S.cfg.edits = cfg.edits; }  // map edits follow
  S.map = Object.assign(mapDefaults(), clone(cb.map || {}));
  saveMap();
  S.pick = { vehicle: v.id, scenario: cb.sid, variant: (S.variants || []).some(x => x.id === cb.variantId) ? cb.variantId : '' };
  savePick();
  const diff = DIFFS.includes(cb.mission?.difficulty) ? cb.mission.difficulty : '';  // older saves: the game's briefing asks
  S.mission = { missionType: cb.mission?.missionType || '', title: cb.mission?.title || '', fileName: cb.mission?.fileName || '', description: cb.mission?.description || '', key: missionKey(),
    difficulty: diff, diffSet: diff ? { ...S.mission.diffSet, [diff]: clone(cb.mission.difficultySettings || {}) } : S.mission.diffSet || {} };
  saveMission();
  renderPickbar();
  if (S.sel) renderDrawer();
  return true;
}

async function refreshMissions() {
  try { S.missions = await api('missions'); } catch { S.missions = []; }
  const game = !!S.status.gameDir;
  libHelp('missions', t('missions.help', { launch: where('launch') }));
  $('#missionNote').innerHTML = game ? '' : noGameHTML('missions.needGame');
  $('#btnOpenFolder').disabled = !game;
  $('#missionCount').textContent = (S.combos.length + S.missions.length) || '';
  $('#comboList').innerHTML = S.combos.length ? S.combos.map(cb => {
    const v = S.byId.get(cb.vehicle), s = S.scenarios.find(x => x.id === cb.sid);
    const ok = v && s;
    return `<div class="list-item">${listThumb(cb.vehicle)}
      <div class="list-main"><div class="list-title">${v ? flagHTML(v.n) : ''}<span>${esc(cb.name)}</span>${libChips(cb, ok)}</div>
        <div class="list-sub">${esc(v ? I18N.unit(v.id) : cb.vehicle)} + ${esc(cb.variantName || (s ? scenarioName(s) : cb.sid))} · ${listDate(cb.created)}</div></div>
      <div class="list-actions">${libBtn('data-cchoose', cb.id, 'maps.choose', { off: !ok })}
        ${libBtn('data-ccreate', cb.id, 'action.generate', { ic: 'file', off: !ok || !game })}
        ${libBtn('data-cshare', cb.id, 'share.button', { ic: 'share' })}
        ${libDelete('data-cdel', cb.id)}</div></div>`;
  }).join('') : S.missions.length ? `<p class="muted">${esc(t('library.savedNone', { where: where('launch') }))}</p>`
    : libEmpty('file', t('combo.empty'), 'vehicles', 'library.toDrive');
  renderGameMissions();
}

// Created in the game: each one can be picked, and the picked ones deleted at once (a second click confirms)
function renderGameMissions() {
  const el = $('#missionList'), pick = S.missionPick ||= new Set();
  // nothing at all: the list above says it; no game: the block under the head does
  if (!S.missions.length) { el.innerHTML = S.combos.length && S.status.gameDir ? `<p class="muted">${esc(t('missions.empty'))}</p>` : ''; return; }
  for (const f of [...pick]) if (!S.missions.some(m => m.file === f)) pick.delete(f);  // gone meanwhile
  const bulk = isArmed('bulk:missions'), n = I18N.num(pick.size);
  const label = bulk ? `${t('action.armDelete')} (${n})` : pick.size ? t('library.deletePicked', { n }) : t('action.delete');
  const bar = S.missions.length > 1 ? `<div class="mm-bulk"><label class="mm-all"><input type="checkbox" data-mpickall${pick.size === S.missions.length ? ' checked' : ''}><span>${esc(t('library.pickAll'))}</span></label>
    <button class="btn btn-sm ${armClass('bulk:missions')}" data-mdelpicked${pick.size ? '' : ' disabled'}>${icon('trash', 'ic-sm')}<span>${esc(label)}</span></button></div>` : '';
  el.innerHTML = bar + S.missions.map(m => {
    const vid = m.vehicle || (m.package ? '' : m.file.replace(/^wtftd_/, '').replace(/\.blk$/, ''));
    const v = S.byId.get(vid), name = m.package ? m.title || m.file.split('/').pop().replace(/\.blk$/, '') : v ? I18N.unit(v.id) : vid;
    // a package's (Mods -> Vehicles): as the game lists it, with the package it came with; it has no setup to share
    const picker = S.missions.length > 1 ? `<label class="mm-pick"><input type="checkbox" data-mpick="${esc(m.file)}"${pick.has(m.file) ? ' checked' : ''} aria-label="${esc(name)}"></label>` : '';
    return `<div class="list-item">${picker}${vid ? listThumb(vid) : `<div class="list-thumb">${icon('file')}</div>`}
      <div class="list-main"><div class="list-title">${v && v.n !== 'other' ? flagHTML(v.n) : ''}<span>${esc(name)}</span>${m.package ? `<span class="chip dim">${esc(m.package)}</span>` : ''}</div>
        <div class="list-sub"><code>${esc(m.file)}</code> · ${new Date(m.mtime * 1000).toLocaleString(I18N.code)}</div></div>
      <div class="list-actions">${v ? `<button class="btn btn-sm" data-open="${esc(vid)}" data-file="${esc(m.file)}"><span>${esc(t('maps.choose'))}</span></button>` : ''}
        ${v && !m.package ? libBtn('data-fshare', m.file, 'share.button', { ic: 'share' }) : ''}
        <button class="btn btn-sm ${armClass('mission:' + m.file)}" data-delm="${esc(m.file)}">${icon('trash', 'ic-sm')}<span>${esc(t(isArmed('mission:' + m.file) ? 'action.armDelete' : 'action.delete'))}</span></button></div></div>`;
  }).join('');
}

const missionSetup = async file => {
  try { return await api('mission-setup/' + encodeURIComponent(file.replace(/\.blk$/, ''))); } catch { return null; }
};

function onMissionPick(e) {
  const box = e.target;
  if (box.dataset.mpick !== undefined) S.missionPick[box.checked ? 'add' : 'delete'](box.dataset.mpick);
  else if (box.dataset.mpickall !== undefined) S.missionPick = new Set(box.checked ? S.missions.map(m => m.file) : []);
  else return;
  disarm();  // the count changed
  renderGameMissions();
}

async function onMissionListClick(e) {
  const b = e.target.closest('button');
  if (!b || b.disabled) return;
  if (b.dataset.mdelpicked !== undefined) {
    if (!armed('bulk:missions', { render: renderGameMissions })) return;
    try { S.missions = await api('delete-mission', { files: [...S.missionPick] }); } catch (err) { toastErr(err); }
    S.missionPick.clear();
    return refreshMissions();
  }
  const cb = S.combos.find(x => x.id === (b.dataset.cchoose || b.dataset.ccreate || b.dataset.cshare || b.dataset.cdel));
  if (cb) {
    if (b.dataset.cchoose) { if (await applyCombo(cb)) await goStep('launch'); }
    else if (b.dataset.ccreate) { if (await applyCombo(cb)) createFromPick(b); }
    else if (b.dataset.cshare) shareOwn(cb, shareMission);
    else if (b.dataset.cdel) {
      const back = takeOut(() => S.combos, cb);
      persistCombos();
      undoToast({ title: t('action.deleted', { name: cb.name }), undo: () => { back(); persistCombos(); } });
      setTimeout(() => forgetImported(cb.imported), 10500);
    }
    return;
  }
  if (b.dataset.open) {
    // restore the exact setup the mission was created with (cheats, mods, loadout…) when we have it
    const cfg = await missionSetup(b.dataset.file);
    await openVehicle(b.dataset.open, cfg?.vehicle === b.dataset.open ? cfg : null, { select: true });
    await goStep('launch');
  } else if (b.dataset.fshare) {
    const cfg = await missionSetup(b.dataset.fshare);
    if (cfg?.vehicle) openShareObj(shareMission(comboFromSetup(cfg, cfg.title || b.dataset.fshare)), cfg.title || b.dataset.fshare);
    else toast({ title: t('share.noSetup'), err: true });
  } else if (b.dataset.delm) {
    if (!armed('mission:' + b.dataset.delm, { render: renderGameMissions })) return;
    try { S.missions = await api('delete-mission', { file: b.dataset.delm }); } catch (err) { toastErr(err); }
    refreshMissions();
  }
}

// a full setup (a created mission's, or an old shared code) as a saved mission
function comboFromSetup(cfg, name) {
  return {
    id: newId(), name: String(name || cfg.title || I18N.unit(cfg.vehicle)).slice(0, 100), vehicle: cfg.vehicle, cfg: vehicleOnly(cfg),
    sid: cfg.scenario, variantId: '', variantName: '', edits: cfg.edits && cfg.edits.sid === cfg.scenario ? cfg.edits : null,
    map: mapSettingsOf(cfg), mission: { missionType: cfg.missionType || '', title: cfg.title || '', fileName: cfg.fileName || '', description: cfg.description || '' }, created: Date.now(),
  };
}

// ------------------------------------------------------------------ sharing
const shareVehicle = (cfg, vehicle, name) => ({ app: 'WTFTD', v: 2, kind: 'vehicle', name, vehicle, cfg: vehicleOnly({ ...cfg, vehicle }) });
const shareMap = sv => ({ app: 'WTFTD', v: 2, kind: 'map', name: sv.name, sid: sv.sid, edits: sv.edits || null, map: sv.map || null });
const shareMission = cb => {
  const { id, created, variantId, ...rest } = cb;
  return { app: 'WTFTD', v: 2, kind: 'mission', ...rest };
};

// an imported code / file into its list
async function importShared(text) {
  try {
    const data = await decodeShare(text);
    const kind = data.kind || (data.cfg?.scenario ? 'mission' : 'vehicle');  // v1 codes: a full setup
    if (kind === 'weapon') {  // My weapons (myweapons.js)
      const name = await mwImport(data);
      $('#dlgImport').close();
      toast({ title: t('share.imported', { name }), sub: t('share.importedHint.weapon', { where: where('myweapons') }) });
      return;
    }
    const vehicle = data.vehicle || data.cfg?.vehicle;
    if (kind !== 'map' && !S.byId.has(vehicle)) throw new Error(t('share.unknownVehicle', { id: vehicle, where: where('settings:source') }));
    const sid = data.sid || data.cfg?.scenario;
    if (kind !== 'vehicle' && !S.scenarios.some(x => x.id === sid)) throw new Error(t('share.unknownMap', { id: sid, where: where('settings:source') }));
    let name = data.name || data.title || data.cfg?.title || '';
    if (kind === 'vehicle') {
      name ||= I18N.unit(vehicle);
      S.setups.unshift({ id: newId(), name, vehicle, cfg: vehicleOnly({ ...data.cfg, vehicle }), created: Date.now() });
      await persistSetups();
      showView('setups');
    } else if (kind === 'map') {
      name ||= scenarioName(S.scenarios.find(x => x.id === sid));
      (S.variants ||= []).push({ id: 'v' + newId(), name, sid, edits: data.edits || null, map: data.map || null });
      await persistVariants();
      showView('mymaps');
    } else if (kind === 'challenge') {
      await cgImport(data);
    } else {
      const cb = data.v === 2 ? { ...data, id: newId(), created: Date.now(), variantId: '' } : comboFromSetup(data.cfg, name);
      delete cb.app; delete cb.v; delete cb.kind;
      if (cb.mission) cb.mission.fileName = '';  // the sharer's file name: it would replace a mission of that name here, unasked
      name = cb.name ||= I18N.unit(vehicle);
      S.combos.unshift(cb);
      await persistCombos();
      showView('missions');
    }
    $('#dlgImport').close();
    toast({ title: t('share.imported', { name }), sub: t('share.importedHint.' + kind, { where: where({ vehicle: 'setups', map: 'mymaps', mission: 'missions', challenge: 'challenges' }[kind] || 'missions') }), ms: 6000 });
  } catch (e) { if ($('#dlgImport').open) importErr(e.message || String(e)); else toastErr(e); }  // a dropped file has no dialog
}

// a War Thunder user mission (.zip or .blk): the mission as its creator made it in My missions, its map in My maps and
// its vehicle in My setups, each usable on its own; imported again, they replace the ones it gave before
async function importGameMission(f) {
  try {
    if (f.size > 1.4e6) throw Object.assign(new Error('size'), { data: { code: 'size' } });
    const data = await new Promise((ok, ko) => {
      const r = new FileReader();
      r.onload = () => ok(String(r.result).split(',')[1] || '');
      r.onerror = () => ko(r.error);
      r.readAsDataURL(f);
    });
    const res = await api('map-import', { name: f.name, data });
    await addImportedMissions(res.missions);
    $('#dlgImport').close();
  } catch (e) {
    const msg = e.data?.code ? t('share.gameErr.' + e.data.code) : t('toast.error', { msg: e.message || e });
    if ($('#dlgImport').open) importErr(msg); else toast({ title: msg, err: true, ms: 10000 });
  }
}

// each game mission: its map in My maps, and with a vehicle WTFTD knows, the mission as made in My missions and the vehicle
// in My setups; imported again, they replace the ones it gave before
async function addImportedMissions(missions) {
  {
    for (const { scenario: s, vehicle: cfg } of missions) {
      const mine = x => x.imported !== s.id;
      S.scenarios = S.scenarios.filter(x => x.id !== s.id).concat(s);
      S.variants = (S.variants || []).filter(mine);
      S.setups = S.setups.filter(mine);
      S.combos = S.combos.filter(mine);
      S.variants.push({ id: 'v' + newId(), name: s.name, sid: s.id, edits: null, map: null, imported: s.id });
      if (cfg) {  // a vehicle WTFTD knows: the mission plays as made, and the vehicle elsewhere
        // its setup as WTFTD makes one (the game's load, its defaults), the mission's own choices over it
        const v = S.byId.get(cfg.vehicle);
        let d = S.details.get(cfg.vehicle);
        if (!d) { d = await api('vehicle/' + encodeURIComponent(cfg.vehicle)); S.details.set(cfg.vehicle, d); }
        const base = vehicleOnly(defaultCfg(v, d));
        Object.assign(cfg, { ...base, preset: cfg.preset || base.preset, ammo: cfg.ammo.length ? cfg.ammo : base.ammo, allMods: cfg.allMods });
        S.setups.unshift({ id: newId(), name: `${I18N.unit(cfg.vehicle)} · ${s.name}`.slice(0, 100), vehicle: cfg.vehicle, cfg: vehicleOnly(cfg), created: Date.now(), imported: s.id });
        S.combos.unshift({ ...comboFromSetup({ ...cfg, scenario: s.id, title: s.name, description: s.description, missionType: 'singleMission', fileName: `wtftd_${s.id}` }, s.name), imported: s.id });
      }
    }
    await persistVariants();
    await persistSetups();
    await persistCombos();
    const unknown = missions.filter(m => !m.vehicle && !m.scenario.placed).map(m => m.scenario.name);
    const placed = missions.filter(m => m.scenario.placed).map(m => m.scenario.name);  // no player of its own: WTFTD put one
    if (missions.length) toast({ title: t('share.imported', { name: missions.map(m => m.scenario.name).join(', ') }),
      sub: placed.length ? t('share.importedHint.gameNoPlayer', { maps: where('mymaps'), names: placed.join(', ') })
        : unknown.length ? t('share.importedHint.gameMapOnly', { maps: where('mymaps'), names: unknown.join(', ') })
        : t('share.importedHint.game', { missions: where('missions'), maps: where('mymaps'), vehicles: where('setups') }), ms: 8000 });
  }
}

// an imported mission none of whose entries is left in My maps or My missions: its copy goes, and from the Maps tab
function forgetImported(sid) {
  if (!sid || (S.variants || []).some(v => v.sid === sid) || S.combos.some(c => c.sid === sid)) return;
  api('map-import-delete', { sid }).catch(toastErr);
  S.scenarios = S.scenarios.filter(x => x.id !== sid);
  if (S.pick.scenario === sid) { S.pick.scenario = ''; S.pick.variant = ''; savePick(); renderPickbar(); }
}

// ------------------------------------------------------------------ wiring
function bindLibrary() {
  $('#myMapList').addEventListener('click', onMyMapsClick);
  $('#comboList').addEventListener('click', onMissionListClick);
  disarmOnLeave($('#missionList'));
  // the empty states' buttons: to the page that fills the list
  document.addEventListener('click', e => {
    const go = e.target.closest('[data-libgo]')?.dataset.libgo;
    if (go) go === 'clear' ? clearFilters() : go === 'maps' ? goStep('maps') : showView(go);
  });
  for (const id of ['#btnImportMaps', '#btnImportMissions']) $(id).addEventListener('click', openImport);
  loadCombos().then(refreshMissions);
  loadVariants().then(() => { if (!$('#view-mymaps').classList.contains('hidden')) renderMyMaps(); $('#myMapCount').textContent = (S.variants || []).length || ''; });
}
