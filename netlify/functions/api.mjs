// FLOZENTH Schnittstelle auf Netlify: Artikel, Fotos, Shop-Angaben und Anmeldung.
// Gespeichert wird alles in Netlify Blobs (Speicher "flozenth"), es braucht kein Firebase.
// Pflicht-Einstellung bei Netlify (Umgebungsvariable): ADMIN_PASSWORD, mindestens 8 Zeichen.
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';

const SESSION_MS = 7 * 24 * 3600 * 1000;
const MAX_FAILS = 5, LOCK_MS = 15 * 60 * 1000;
const MAX_IMG = 900000; // Bytes nach dem Verkleinern im Browser
const BADGES = ['', 'Neu', 'Angebot', 'Bestseller', 'Limitiert'];

export const DEFAULT_SHOP = {
  name: 'FLOZENTH',
  tagline: '3D-Druck aus der Werkstatt: Alltagshelfer, Deko und Einzelstücke. Jeder Artikel wird auf Bestellung gedruckt.',
  email: '',
  legal: 'Hinweis: Alle Preise in Euro. Lieferzeit je nach Druckdauer ca. 3 bis 7 Tage.'
};

function password() { return String(process.env.ADMIN_PASSWORD || ''); }
function configured() { return password().length >= 8; }
function secret() { return crypto.createHash('sha256').update('flozenth-session:' + password()).digest(); }
function sign(text) { return crypto.createHmac('sha256', secret()).update(text).digest('hex'); }
function makeToken() { const exp = String(Date.now() + SESSION_MS); return exp + '.' + sign(exp); }
function tokenValid(tok) {
  if (!configured() || typeof tok !== 'string') return false;
  const [exp, sig] = tok.split('.');
  if (!exp || !sig || !/^\d+$/.test(exp) || Number(exp) < Date.now()) return false;
  const want = sign(exp);
  return sig.length === want.length && crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(want));
}
function cookies(req) {
  const out = {};
  String(req.headers.get('cookie') || '').split(';').forEach(p => {
    const i = p.indexOf('=');
    if (i > 0) out[p.slice(0, i).trim()] = decodeURIComponent(p.slice(i + 1).trim());
  });
  return out;
}
function isAdmin(req) { return tokenValid(cookies(req).fz_session); }
function cookie(val, maxAge) { return 'fz_session=' + val + '; Max-Age=' + maxAge + '; Path=/; HttpOnly; Secure; SameSite=Strict'; }

function json(status, body, headers) {
  return new Response(JSON.stringify(body), { status, headers: Object.assign({ 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }, headers || {}) });
}
function err(status, msg) { return json(status, { error: msg }); }

function str(v, n) { return String(v == null ? '' : v).trim().slice(0, n); }
function money(v) { const n = Number(v); return Number.isFinite(n) && n > 0 ? Math.round(n * 100) / 100 : 0; }
function cleanProduct(b, id, old) {
  const stock = (b.stock === null || b.stock === undefined || b.stock === '') ? null : Math.max(0, Math.floor(Number(b.stock) || 0));
  const price = money(b.price), oldPrice = money(b.oldPrice);
  const badge = BADGES.includes(b.badge) ? b.badge : '';
  return {
    id,
    name: str(b.name, 120),
    price,
    oldPrice: oldPrice > price ? oldPrice : 0,
    badge,
    featured: b.featured === true,
    cat: str(b.cat, 40),
    material: str(b.material, 40),
    size: str(b.size, 60),
    desc: str(b.desc, 1000),
    stock,
    imgV: old ? old.imgV || 0 : 0,
    created: old ? old.created : Date.now()
  };
}
function cleanShop(b) {
  return {
    name: str(b.name, 60) || 'FLOZENTH',
    tagline: str(b.tagline, 300),
    email: str(b.email, 120),
    legal: String(b.legal == null ? '' : b.legal).slice(0, 1500)
  };
}
function publicProduct(p) {
  return Object.assign({}, p, { img: p.imgV ? '/api/img/' + p.id + '?v=' + p.imgV : '' });
}
function sortProducts(list) {
  return list.sort((a, b) => (Number(b.featured) - Number(a.featured)) || (a.created - b.created) || a.name.localeCompare(b.name, 'de'));
}
function parseDataImage(s) {
  const m = /^data:image\/(jpeg|png|webp);base64,([A-Za-z0-9+/=]+)$/.exec(s || '');
  if (!m) return null;
  const buf = Buffer.from(m[2], 'base64');
  return { type: 'image/' + m[1], buf };
}

async function readProducts(store) { return (await store.get('products', { type: 'json' })) || []; }
async function readShop(store) { return Object.assign({}, DEFAULT_SHOP, (await store.get('shop', { type: 'json' })) || {}); }

function ipKey(context, req) {
  const ip = (context && context.ip) || req.headers.get('x-nf-client-connection-ip') || 'unknown';
  return 'auth/' + crypto.createHash('sha256').update(ip).digest('hex').slice(0, 32);
}

async function readBody(req) {
  const t = await req.text();
  if (t.length > 2_000_000) throw Object.assign(new Error('Die Daten sind zu groß.'), { status: 413 });
  try { return t ? JSON.parse(t) : {}; } catch (e) { throw Object.assign(new Error('Ungültige Daten.'), { status: 400 }); }
}

export async function handle(req, context, store) {
  const url = new URL(req.url);
  const parts = url.pathname.replace(/^\/api\/?/, '').split('/').filter(Boolean);
  const method = req.method;
  const route = parts[0] || '';
  const write = method !== 'GET' && method !== 'HEAD';

  // Schutz vor fremden Seiten: schreibende Anfragen nur mit JSON und eigenem Kopf
  if (write && req.headers.get('x-flozenth') !== '1') return err(403, 'Nicht erlaubt.');

  try {
    if (route === 'data' && method === 'GET') {
      const [shop, products] = await Promise.all([readShop(store), readProducts(store)]);
      return json(200, { shop, products: sortProducts(products).map(publicProduct) });
    }

    if (route === 'img' && method === 'GET' && parts[1]) {
      const r = await store.getWithMetadata('img/' + parts[1], { type: 'arrayBuffer' });
      if (!r) return new Response('Nicht gefunden', { status: 404 });
      return new Response(r.data, { status: 200, headers: {
        'Content-Type': /^image\/(jpeg|png|webp)$/.test(r.metadata && r.metadata.type) ? r.metadata.type : 'image/jpeg',
        'Cache-Control': 'public, max-age=31536000, immutable',
        'X-Content-Type-Options': 'nosniff'
      } });
    }

    if (route === 'me' && method === 'GET') return json(200, { admin: isAdmin(req), configured: configured() });

    if (route === 'login' && method === 'POST') {
      if (!configured()) return err(503, 'Das Verwaltungs-Passwort ist noch nicht eingerichtet (ADMIN_PASSWORD bei Netlify).');
      const key = ipKey(context, req);
      const lock = (await store.get(key, { type: 'json' })) || { n: 0, until: 0 };
      if (lock.until > Date.now()) return err(429, 'Zu viele Versuche. Bitte warte 15 Minuten.');
      const body = await readBody(req);
      const given = crypto.createHash('sha256').update(String(body.password || '')).digest();
      const want = crypto.createHash('sha256').update(password()).digest();
      if (!crypto.timingSafeEqual(given, want)) {
        lock.n = (lock.until && lock.until <= Date.now() ? 0 : lock.n) + 1;
        lock.until = lock.n >= MAX_FAILS ? Date.now() + LOCK_MS : 0;
        if (lock.n >= MAX_FAILS) lock.n = 0;
        await store.setJSON(key, lock);
        return err(401, 'Passwort stimmt nicht.');
      }
      await store.delete(key);
      return json(200, { ok: true }, { 'Set-Cookie': cookie(makeToken(), SESSION_MS / 1000) });
    }

    if (route === 'logout' && method === 'POST') return json(200, { ok: true }, { 'Set-Cookie': cookie('', 0) });

    // Ab hier nur angemeldet
    if (write && !isAdmin(req)) return err(401, 'Nicht angemeldet.');

    if (route === 'shop' && method === 'PUT') {
      const shop = cleanShop(await readBody(req));
      await store.setJSON('shop', shop);
      return json(200, { ok: true, shop });
    }

    if (route === 'products' && parts[1] && /^[A-Za-z0-9_-]{1,40}$/.test(parts[1])) {
      const id = parts[1];
      const list = await readProducts(store);
      const i = list.findIndex(p => p.id === id);
      if (method === 'DELETE') {
        if (i >= 0) list.splice(i, 1);
        await store.setJSON('products', list);
        await store.delete('img/' + id);
        return json(200, { ok: true });
      }
      if (method === 'PUT') {
        const body = await readBody(req);
        const p = cleanProduct(body, id, i >= 0 ? list[i] : null);
        if (!p.name) return err(400, 'Bitte gib dem Artikel einen Namen.');
        // Foto: neues Bild (data:...), leer = entfernen, sonst bleibt das alte
        if (typeof body.img === 'string' && body.img.startsWith('data:')) {
          const im = parseDataImage(body.img);
          if (!im) return err(400, 'Dieses Bildformat geht nicht. Nimm JPG, PNG oder WebP.');
          if (im.buf.length > MAX_IMG) return err(413, 'Das Foto ist zu groß. Nimm ein kleineres Bild.');
          await store.set('img/' + id, im.buf, { metadata: { type: im.type } });
          p.imgV = Date.now();
        } else if (!body.img) {
          if (p.imgV) await store.delete('img/' + id);
          p.imgV = 0;
        }
        if (i >= 0) list[i] = p; else list.push(p);
        if (list.length > 500) return err(400, 'Zu viele Artikel.');
        await store.setJSON('products', list);
        return json(200, { ok: true, product: publicProduct(p) });
      }
    }

    return err(404, 'Nicht gefunden.');
  } catch (e) {
    if (e && e.status) return err(e.status, e.message);
    console.error(e);
    return err(500, 'Da ist etwas schiefgelaufen. Bitte versuche es noch einmal.');
  }
}

export default async (req, context) => handle(req, context, getStore({ name: 'flozenth', consistency: 'strong', region: 'eu-central-1' }));

export const config = { path: '/api/*' };
