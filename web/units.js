/* WTFTD - the units values are shown in (Settings, Units: issue #38). The data stays metric: only the text changes.
   A unit key is the metric unit, or 'vs' for a vertical speed (m/s, but ft/min in aviation). */
'use strict';

const U_FT = 0.3048, U_MI = 1.609344, U_NM = 1.852, U_LB = 0.45359237, U_TN = 0.90718474;  // m, km, km, kg, t (short ton)
// {set: {metric unit: [shown unit, factor]}}
const UNIT_SETS = {
  imperial: { 'km/h': ['mph', 1 / U_MI], m: ['ft', 1 / U_FT], km: ['mi', 1 / U_MI], 'm/s': ['ft/s', 1 / U_FT], vs: ['ft/s', 1 / U_FT],
    kg: ['lb', 1 / U_LB], 'kg/s': ['lb/s', 1 / U_LB], 'kg/min': ['lb/min', 1 / U_LB], 'kg/m²': ['lb/ft²', U_FT * U_FT / U_LB],
    t: ['sh tn', 1 / U_TN], 'hp/t': ['hp/sh tn', U_TN] },
  aviation: { 'km/h': ['kn', 1 / U_NM], m: ['ft', 1 / U_FT], km: ['nm', 1 / U_NM], 'm/s': ['ft/s', 1 / U_FT], vs: ['ft/min', 60 / U_FT],
    kg: ['lb', 1 / U_LB], 'kg/s': ['lb/s', 1 / U_LB], 'kg/min': ['lb/min', 1 / U_LB], 'kg/m²': ['lb/ft²', U_FT * U_FT / U_LB],
    t: ['sh tn', 1 / U_TN], 'hp/t': ['hp/sh tn', U_TN] },
};
const UNIT_BASE = { vs: 'm/s', disp: 't' };
const unitsPref = () => (UNIT_SETS[store.get('units', 'metric')] ? store.get('units', 'metric') : 'metric');

// [the value in the chosen units, its unit] for a metric value and its unit key
function uconv(x, unit) {
  const c = UNIT_SETS[unitsPref()]?.[unit];
  return c ? [x * c[1], c[0]] : [x, UNIT_BASE[unit] || unit];
}
const ulabel = unit => uconv(1, unit)[1];
const ufactor = unit => uconv(1, unit)[0];
// a decimal means nothing once a unit makes the number much bigger (m/s to ft/min)
const udigits = (unit, digits) => (ufactor(unit) > 10 ? 0 : digits);

// "123 mph": a metric value in the chosen units, rounded to `digits` decimals
function ufmt(x, unit, digits = 0) {
  if (x == null || !isFinite(x)) return '—';
  const [v, u] = uconv(+x, unit);
  return `${I18N.num(+v.toFixed(udigits(unit, digits)))}${u ? ' ' + u : ''}`;
}

// a field you type in: its metric value shown in the chosen units ('' when none), and what is typed back to metric
const uin = (x, unit) => (x == null || x === '' || !isFinite(x) ? '' : Math.round(x * ufactor(unit)));
const uout = (v, unit) => +v / ufactor(unit);

// a distance in metres: metres or feet up close, km / mi / nm further
function udist(m) {
  if (m == null || !isFinite(m)) return '—';
  const [far, u] = uconv(m / 1000, 'km');
  if (far >= 1) return `${I18N.num(+far.toFixed(far >= 10 ? 0 : 1))} ${u}`;
  return ufmt(m, 'm');
}
