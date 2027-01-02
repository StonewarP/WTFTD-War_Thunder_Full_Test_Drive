/* WTFTD - from one interface to the other (Settings): both pages load this file. Saved data is the same in both. */
'use strict';

document.addEventListener('click', async e => {
  const b = e.target.closest('[data-ui]');
  if (!b || b.disabled) return;
  b.disabled = true;
  try {
    await api('settings', { ui: b.dataset.ui });
    store.set('startView', 'vehicles');  // a page of the other one may not exist here
    location.reload();
  } catch (err) { b.disabled = false; toastErr(err); }
});
