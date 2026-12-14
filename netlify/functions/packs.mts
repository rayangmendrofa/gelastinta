// Study pack pages: /packs/<key>/ shows the full pack to buyers and the free sample to everyone else.
//   /packs/<key>/        maths, mechanics, materials, electronics, fea, advmat, thermo, control, vib,
//                        robotics, library (see lib/packs-config.mjs)
//   /packs/buy/<item>    goes to that item on Ko-fi (or the Ko-fi shop until its code is set)
//   /packs/signin/       ask for a sign in link by email
//   /packs/signout/      forget this browser
//   /packs/td/<key>      a 3D teardown page for buyers of its pack (the full pack fetches it)
// Access is checked here on the server; the full files are encrypted in packs-data/ and only
// decrypted for a signed in buyer who owns the pack. See lib/packs-core.mjs for the settings.
import zlib from 'node:zlib'
import type { Config } from '@netlify/functions'
import { PACKS, ITEMS, buyUrl } from '../../lib/packs-config.mjs'
import {
  isPack, sessionEmail, getBuyer, owns, fullHtml, sampleGz, jsText, page, esc, clearCookie, safeNext, hasKey, teardownFor, OWNER_EMAIL,
} from '../../lib/packs-core.mjs'

const send = (req: Request, html: string | Buffer, gz?: Buffer) => {
  const headers: Record<string, string> = {
    'content-type': 'text/html; charset=utf-8',
    'cache-control': 'private, no-store',
    'x-robots-tag': 'noindex',
    vary: 'cookie, accept-encoding',
  }
  const body = gz || zlib.gzipSync(typeof html === 'string' ? Buffer.from(html) : html, { level: 6 })
  if (/\bgzip\b/.test(req.headers.get('accept-encoding') || '')) {
    headers['content-encoding'] = 'gzip'
    return new Response(body, { headers })
  }
  return new Response(zlib.gunzipSync(body), { headers })
}

const signinPage = (next: string, email: string, packs: string[]) => {
  const owned = packs.filter((p) => PACKS[p as keyof typeof PACKS])
  return page('Sign in', `<p class="kicker">Study packs</p><h1>${email ? 'You are signed in' : 'Open your study packs'}</h1>
${email ? `<p>Signed in as <b>${esc(email)}</b>.</p>${owned.length ? `<p>Your packs:</p><ul>${owned.map((p) => `<li><a href="/packs/${p}/">${PACKS[p as keyof typeof PACKS].name}</a></li>`).join('')}</ul>` : `<p>No packs are linked to this email yet. If you just paid on Ko-fi, give it a minute and reload. Still nothing? Email <a href="mailto:${OWNER_EMAIL}">${OWNER_EMAIL}</a>.</p>`}
<p class="muted">Not you? <a href="/packs/signout/">Sign out</a></p>` : `<p>Enter the email you used on Ko-fi and I will send you a sign in link. It keeps this browser signed in for a year.</p>
<form method="post" action="/api/packs/link"><input type="email" name="email" required placeholder="you@example.com" aria-label="Email" autocomplete="email"><input type="hidden" name="next" value="${esc(next)}"><button type="submit">Send my link</button></form>
<p class="muted">Not bought a pack yet? <a href="/products/#packs">See the study packs</a>.</p>`}`)
}

// Added when a pack is served, so the packs need no rebuild (the full packs need no reseal):
//   maths in Cambria Math (Windows and Office); other devices fall back to Cambria, then STIX Two Text
//   (the pack source, style.css --f-math, matches);
//   the site layer in src/static/packs-ui: a strip back to gelastinta.com, a phone friendly header,
//   the lesson as a book you turn page by page, the sample bar styles, and the progress game
//   (game.js: levels, a daily goal, a streak, badges and a course deck on the library);
//   link preview tags with the pack's character card from src/og-cards.
// The pack pages have no <head> of their own, and their script holds the text '</head>' and '</body>'
// for the pages it builds, so everything goes straight after the <title>.
const LAYER_V = '2026-12-14d'
const MATH_HEAD = `<link href="https://fonts.googleapis.com/css?family=STIX+Two+Text:400,400i&amp;display=swap" rel="stylesheet"><style data-gt-math>:root .eq,:root .m,:root var{font-family:'Cambria Math',Cambria,'STIX Two Text','Times New Roman',serif}</style>`
const SITE = 'https://gelastinta.com'
const shareTags = (key: string) => {
  const p = PACKS[key as keyof typeof PACKS]
  const title = p.library ? 'GelasTinta Library · every study pack in one place' : `${p.name} · GelasTinta study pack`
  const desc = p.library
    ? 'Ten engineering courses in one cabinet: lessons you turn like a book, live labs, practice problems with worked steps and quizzes. The first sheet of every course is free.'
    : `GelasTinta ${p.name}: lessons you turn like a book, live labs, practice problems with worked steps and quizzes. The first sheet is free.`
  const img = `${SITE}/og/card-packs-${key}.jpg`
  return `<meta property="og:type" content="website"><meta property="og:site_name" content="GelasTinta"><meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(desc)}"><meta property="og:url" content="${SITE}/packs/${key}/"><meta property="og:image" content="${img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="${img}">`
}
const VIEWPORT = '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
const layer = (key: string) => `${MATH_HEAD}${shareTags(key)}<link rel="stylesheet" href="/packs-ui/shell.css?v=${LAYER_V}"><link rel="stylesheet" href="/packs-ui/game.css?v=${LAYER_V}"><script src="/packs-ui/shell.js?v=${LAYER_V}" defer></script><script src="/packs-ui/game.js?v=${LAYER_V}" defer></script>`
const withLayer = (h: string, key: string) => {
  if (h.includes('data-gt-layer')) return h
  const add = `<meta name="gt-layer" data-gt-layer>${layer(key)}`
  const t = h.indexOf('</title>')
  const out = t >= 0 ? h.slice(0, t + 8) + add + h.slice(t + 8) : add + h
  // The pack files carry no doctype or viewport tag of their own (the only viewport text in them sits inside a
  // script), so phones laid them out 980 px wide and browsers drew them in quirks mode. Both go first.
  return /^\s*<!doctype/i.test(out) ? out : `<!doctype html><meta charset="utf-8">${VIEWPORT}` + out
}

export default async (req: Request) => {
  const url = new URL(req.url)
  const parts = url.pathname.split('/').filter(Boolean) // ['packs', ...]
  const a = parts[1] || ''
  if (!a) return Response.redirect(new URL('/products/#packs', url.origin).toString(), 302)

  if (a === 'buy') {
    const item = parts[2] || ''
    return Response.redirect(ITEMS[item as keyof typeof ITEMS] ? buyUrl(item) : buyUrl(''), 302)
  }
  if (a === 'signout') {
    return new Response(null, { status: 303, headers: { location: '/products/#packs', 'set-cookie': clearCookie(), 'cache-control': 'no-store' } })
  }
  const email = sessionEmail(req)
  if (a === 'signin') {
    const rec = email ? await getBuyer(email) : null
    return signinPage(safeNext(url.searchParams.get('next') || ''), rec ? email : '', rec ? rec.packs : [])
  }
  if (a === 'td') {
    // a 3D teardown page, fetched by the full pack when a buyer opens the 3D model
    const td = teardownFor(parts[2] || '')
    if (!td || parts.length > 3) return new Response('Not found', { status: 404 })
    const rec = email ? await getBuyer(email) : null
    if (!owns(rec, td.pack)) return new Response('This 3D model is part of the full pack.', { status: 403, headers: { 'cache-control': 'no-store' } })
    const text = td.text()
    if (!text) return new Response('Not available', { status: 503 })
    const headers: Record<string, string> = { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'private, max-age=3600', 'x-robots-tag': 'noindex', vary: 'cookie, accept-encoding' }
    if (/\bgzip\b/.test(req.headers.get('accept-encoding') || '')) { headers['content-encoding'] = 'gzip'; return new Response(zlib.gzipSync(Buffer.from(text), { level: 6 }), { headers }) }
    return new Response(text, { headers })
  }
  if (!isPack(a) || parts.length > 2) return page('Not found', '<h1>No such pack</h1><p><a href="/products/#packs">See all study packs</a></p>', 404)
  if (!url.pathname.endsWith('/')) return Response.redirect(new URL(`/packs/${a}/`, url.origin).toString(), 301)

  const rec = email ? await getBuyer(email) : null
  if (owns(rec, a)) {
    const html = hasKey() ? fullHtml(a) : null
    if (html) return send(req, withLayer(html, a).replace("licensee: '__LICENSEE__'", `licensee: '${jsText(rec.name || rec.email) || 'Buyer'}'`))
    console.error('PACKS_KEY missing or wrong: serving the sample to a buyer')
  }
  const next = encodeURIComponent(`/packs/${a}/`)
  const sample = zlib.gunzipSync(sampleGz(a)).toString('utf8').split('__GT_NEXT__').join(next)
  return send(req, withLayer(sample, a))
}

export const config: Config = {
  path: ['/packs', '/packs/*'],
  method: ['GET', 'HEAD'],
}
