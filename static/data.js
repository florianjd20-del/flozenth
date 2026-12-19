// Datenschicht: Netlify (Schnittstelle /api, Speicher Netlify Blobs).
// Ist die Schnittstelle nicht erreichbar (z. B. beim Ausprobieren auf dem eigenen Rechner), läuft alles im Demo-Modus mit localStorage.

export let isDemo = false;

export const DEFAULT_SHOP = {
  name: 'FLOZENTH',
  tagline: '3D-Druck aus der Werkstatt: Alltagshelfer, Deko und Einzelstücke. Jeder Artikel wird auf Bestellung gedruckt.',
  email: '',
  legal: 'Hinweis: Alle Preise in Euro. Lieferzeit je nach Druckdauer ca. 3 bis 7 Tage.'
};
export const BADGES = ['Neu', 'Angebot', 'Bestseller', 'Limitiert'];
const DEMO_PRODUCTS = [
  { id: 'p1', name: 'Kabelhalter Schreibtisch', price: 6.5, cat: 'Alltag', material: 'PLA', size: '60 x 25 x 20 mm', desc: 'Hält bis zu fünf Kabel an der Tischkante. Selbstklebend montierbar.', img: '', stock: 5, created: 1 },
  { id: 'p2', name: 'Spiralvase', price: 19.9, oldPrice: 24, badge: 'Angebot', featured: true, cat: 'Deko', material: 'PETG', size: 'Höhe 180 mm', desc: 'Wasserdichte Vase im Vasenmodus gedruckt, in mehreren Farben.', img: '', stock: 3, created: 2 },
  { id: 'p3', name: 'Handyständer verstellbar', price: 12.9, badge: 'Neu', cat: 'Alltag', material: 'PLA', size: '110 x 80 x 95 mm', desc: 'Klappbar in drei Winkeln, passt für Handys und kleine Tablets.', img: '', stock: 8, created: 3 },
  { id: 'p4', name: 'Flexi-Drache', price: 9.9, cat: 'Spielzeug', material: 'PLA Silk', size: 'Länge 220 mm', desc: 'Beweglich in einem Stück gedruckt, ohne Zusammenbau.', img: '', stock: 0, created: 4 }
];

// ---- Hilfen ----
function ls(key, fallback) {
  try { var v = localStorage.getItem(key); return v ? JSON.parse(v) : fallback; } catch (e) { return fallback; }
}
function lsSet(key, val) {
  try { localStorage.setItem(key, JSON.stringify(val)); } catch (e) { throw new Error('Der Browser kann im Demo-Modus nichts speichern (Speicher voll oder gesperrt).'); }
}
export function safeImg(src) {
  return /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/.test(src || '') || /^\/api\/img\/[A-Za-z0-9_-]+\?v=\d+$/.test(src || '') ? src : '';
}
function cleanProduct(id, d) {
  return {
    id: id,
    name: String(d.name || d.title || ''),
    price: Number(d.price) || 0,
    oldPrice: Number(d.oldPrice) > Number(d.price) ? Number(d.oldPrice) : 0,
    badge: BADGES.indexOf(d.badge) >= 0 ? d.badge : '',
    featured: d.featured === true,
    cat: String(d.cat || ''),
    material: String(d.material || ''),
    size: String(d.size || ''),
    desc: String(d.desc || d.description || ''),
    img: safeImg(d.img || d.image || ''),
    stock: typeof d.stock === 'number' ? d.stock : null,
    created: d.created && d.created.seconds ? d.created.seconds : (typeof d.created === 'number' ? d.created : 0)
  };
}
function sortProducts(list) {
  return list.sort(function (a, b) { return (Number(b.featured) - Number(a.featured)) || (a.created - b.created) || a.name.localeCompare(b.name, 'de'); });
}

function apiError(r, data) {
  var e = new Error((data && data.error) || ('Fehler ' + r.status));
  e.status = r.status;
  return e;
}
async function api(method, path, body) {
  var o = { method: method, credentials: 'same-origin', headers: { 'X-Flozenth': '1' } };
  if (body !== undefined) { o.headers['Content-Type'] = 'application/json'; o.body = JSON.stringify(body); }
  var r = await fetch('/api/' + path, o);
  var data = null;
  try { data = await r.json(); } catch (e) {}
  if (!r.ok) throw apiError(r, data);
  return data;
}

// Lädt Shop und Artikel einmal. Ohne Schnittstelle: Demo-Modus.
let loading = null;
function load() {
  if (!loading) {
    loading = (async function () {
      var r;
      try { r = await fetch('/api/data', { credentials: 'same-origin' }); } catch (e) { r = null; }
      var data = null;
      if (r && r.ok && /json/.test(r.headers.get('content-type') || '')) { try { data = await r.json(); } catch (e) {} }
      if (!data) {
        if (r && r.status >= 500) throw apiError(r, null);
        isDemo = true;
        return {
          shop: Object.assign({}, DEFAULT_SHOP, ls('flozenth_demo_shop', {})),
          products: sortProducts(ls('flozenth_demo_products', DEMO_PRODUCTS).map(function (d) { return cleanProduct(d.id, d); }))
        };
      }
      isDemo = false;
      return {
        shop: Object.assign({}, DEFAULT_SHOP, data.shop || {}),
        products: sortProducts((data.products || []).map(function (d) { return cleanProduct(d.id, d); }))
      };
    })();
    loading.catch(function () { loading = null; });
  }
  return loading;
}
function refresh() { loading = null; }

// ---- Lesen (öffentlich) ----
export async function getShop() { return (await load()).shop; }
export async function listProducts() { return (await load()).products; }

// ---- Anmeldung ----
const listeners = [];
function tell(u) { listeners.forEach(function (cb) { cb(u); }); }
export let passwordMissing = false;
export async function onAuth(cb) {
  listeners.push(cb);
  await load();
  if (isDemo) { cb(ls('flozenth_demo_user', null)); return; }
  var me = await api('GET', 'me');
  passwordMissing = !me.configured;
  cb(me.admin ? { email: 'admin' } : null);
}
export async function login(email, pw) {
  await load();
  if (isDemo) {
    if (pw !== 'demo') throw new Error('Im Demo-Modus ist das Passwort: demo');
    const u = { email: 'demo' };
    lsSet('flozenth_demo_user', u);
    tell(u);
    return u;
  }
  await api('POST', 'login', { password: pw });
  tell({ email: 'admin' });
}
export async function logout() {
  if (isDemo) { try { localStorage.removeItem('flozenth_demo_user'); } catch (e) {} tell(null); return; }
  await api('POST', 'logout', {});
  tell(null);
}

// ---- Schreiben (nur angemeldet) ----
export function newId() { return 'p' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5); }
export async function saveProduct(p) {
  const data = {
    name: String(p.name || '').trim().slice(0, 120),
    price: Math.round(Math.max(0, Number(p.price) || 0) * 100) / 100,
    oldPrice: Math.round(Math.max(0, Number(p.oldPrice) || 0) * 100) / 100,
    badge: BADGES.indexOf(p.badge) >= 0 ? p.badge : '',
    featured: p.featured === true,
    cat: String(p.cat || '').trim().slice(0, 40),
    material: String(p.material || '').trim().slice(0, 40),
    size: String(p.size || '').trim().slice(0, 60),
    desc: String(p.desc || '').trim().slice(0, 1000),
    img: safeImg(p.img),
    stock: (p.stock === null || p.stock === undefined || p.stock === '') ? null : Math.max(0, Math.floor(Number(p.stock) || 0))
  };
  if (!data.name) throw new Error('Bitte gib dem Artikel einen Namen.');
  if (data.img.length > 1200000) throw new Error('Das Foto ist zu groß. Nimm ein kleineres Bild.');
  if (data.oldPrice <= data.price) data.oldPrice = 0;
  refresh();
  if (isDemo) {
    const list = ls('flozenth_demo_products', DEMO_PRODUCTS);
    const i = list.findIndex(function (x) { return x.id === p.id; });
    if (i >= 0) list[i] = Object.assign({}, list[i], data); else list.push(Object.assign({ id: p.id, created: Date.now() }, data));
    lsSet('flozenth_demo_products', list);
    return;
  }
  await api('PUT', 'products/' + encodeURIComponent(p.id), data);
}
export async function deleteProduct(id) {
  refresh();
  if (isDemo) { lsSet('flozenth_demo_products', ls('flozenth_demo_products', DEMO_PRODUCTS).filter(function (x) { return x.id !== id; })); return; }
  await api('DELETE', 'products/' + encodeURIComponent(id));
}
export async function saveShop(s) {
  const data = {
    name: String(s.name || '').trim().slice(0, 60) || 'FLOZENTH',
    tagline: String(s.tagline || '').trim().slice(0, 300),
    email: String(s.email || '').trim().slice(0, 120),
    legal: String(s.legal || '').slice(0, 1500)
  };
  refresh();
  if (isDemo) { lsSet('flozenth_demo_shop', data); return; }
  await api('PUT', 'shop', data);
}
export function friendlyError(e) {
  if (e instanceof TypeError) return 'Keine Verbindung. Prüfe dein Internet.';
  if (e && e.status === 401 && /Nicht angemeldet/.test(e.message)) return 'Du bist nicht mehr angemeldet. Bitte lade die Seite neu und melde dich an.';
  return (e && e.message) || 'Das hat nicht geklappt.';
}
