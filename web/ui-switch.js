/* WTFTD - from one interface to the other (Settings): both pages load this file. Saved data is the same in both. */
'use strict';

async function switchUi(ui) {
  await api('settings', { ui });
  store.set('uiNews', true);
  store.set('startView', 'vehicles');  // a page of the other one may not exist here
  location.reload();
}

document.addEventListener('click', async e => {
  const b = e.target.closest('[data-ui]');
  if (!b || b.disabled) return;
  b.disabled = true;
  try { await switchUi(b.dataset.ui); }
  catch (err) { b.disabled = false; toastErr(err); }
});

// the classic interface's first start with this version: says once that the new one can be tried, until closed
function uiNews() {
  if (store.get('uiNews', false)) return;
  store.set('uiNews', true);
  toast({
    title: t('ui.news.title'), sub: t('ui.news.sub'), ms: 0,
    actions: [{ label: t('ui.news.try'), primary: true, run: () => switchUi('new').catch(toastErr) }, { label: t('ui.news.later'), run() {} }],
  });
}
