// Link preview cards (1200 x 630) with the GelasTinta character, for the index pages and the study packs.
// Articles keep their own hero photo (META img in build.mjs); these cards are for the pages that list them.
//
//   node tools/og_cards.mjs [--fonts /path/fonts.css] [--only name,name]
//
// Writes src/og-cards/<name>.jpg. build.mjs publishes them as /og/card-<name>.jpg and points the index pages
// at them (META card); netlify/functions/packs.mts points each pack page at /og/card-packs-<key>.jpg.
// Needs Playwright with Chrome (CHROME_PATH) and the site fonts (Titillium Web, Ubuntu Mono, Instrument Serif)
// as a fonts.css; without them the card falls back to system fonts.
import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

const ROOT = path.join(path.dirname(new URL(import.meta.url).pathname), '..');
const ASSETS = path.join(ROOT, 'src', 'assets');
const OUT = path.join(ROOT, 'src', 'og-cards');
const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : ''; };

// sprite sheets from the owner's character pack: one row of frames, 128 x 80 scenes or 76 x 58 portraits
// name: [asset id, frame, kicker, title, line, accent]
const CARDS = {
  home: ['cf0cbbc176dcedea4a1c0d45350432cf', 6, 'Rayang T Mendrofa', 'GelasTinta', 'Ideas as in Ink', '#8EA2FF'],
  projects: ['6e9ac7a9302e60e3e9b1d9e4603c5a7b', 12, 'GelasTinta', 'Projects', 'Dissertations, hobby builds and industry projects', '#FDC57E'],
  talks: ['1d9a1f259b72f3fd455a78fd1f8b8252', 4, 'GelasTinta', 'Talks', 'Logic and laughter', '#C99BCB'],
  products: ['5d09be64373c825146583644681ecd34', 13, 'GelasTinta', 'Products and services', 'Research made readable', '#FDC57E'],
  author: ['830a7c1fe3e504f0c08301fe92d425c3', 0, 'GelasTinta', 'About Rayang', 'Ideas into prototypes, science into stories', '#8EA2FF'],
  'packs-library': ['9a5be7997e4e55b0796ce117cc1ae15a', 5, 'GelasTinta study packs', 'The Library', 'Ten engineering courses in one cabinet', '#A5C8D1'],
  'packs-maths': ['5e57846f1023308734ee379e7a9f60c8', 11, 'GelasTinta study pack', 'Engineering Maths', 'Lessons, labs, practice and quizzes', '#8EA2FF'],
  'packs-mechanics': ['66a00b97639b7843d1f21694a8229805', 12, 'GelasTinta study pack', 'Mechanics', 'Lessons, labs, practice and quizzes', '#8EA2FF'],
  'packs-materials': ['3742938e71d0a117b44d58aea65a3d5b', 15, 'GelasTinta study pack', 'Materials', 'Lessons, labs, practice and quizzes', '#7FC8C0'],
  'packs-electronics': ['2fdde950ebf388af93e9cb2003b24fae', 11, 'GelasTinta study pack', 'Electronics', 'Lessons, labs, practice and quizzes', '#C99BCB'],
  'packs-fea': ['0bdd3b0cc4df29182214044820c55db5', 15, 'GelasTinta study pack', 'Computational Engineering', 'Lessons, labs, practice and quizzes', '#8EA2FF'],
  'packs-advmat': ['7daa6b6a390e9020a0f87db77e7dade6', 13, 'GelasTinta study pack', 'Advanced Materials', 'Lessons, labs, practice and quizzes', '#7FC8C0'],
  'packs-thermo': ['53bea42eceb6fa3f4a5a1fd14be40319', 13, 'GelasTinta study pack', 'Thermodynamics', 'Lessons, labs, practice and quizzes', '#F3A46B'],
  'packs-control': ['09703ba9ec28c13fd5ef3f53552b7a48', 13, 'GelasTinta study pack', 'Control', 'Lessons, labs, practice and quizzes', '#C99BCB'],
  'packs-vib': ['d2e84f22d868d8739a5351cc3aa8e9e5', 3, 'GelasTinta study pack', 'Vibration and Acoustics', 'Lessons, labs, practice and quizzes', '#8EA2FF'],
  'packs-robotics': ['8cd63303a2e7db011a8eb2974f6694b4', 12, 'GelasTinta study pack', 'Robotics and Digital Control', 'Lessons, labs, practice and quizzes', '#C99BCB'],
};

const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

async function frame(id, k) {
  const f = fs.readdirSync(ASSETS).find((x) => x.startsWith(id + '.'));
  const img = sharp(path.join(ASSETS, f));
  const { height } = await img.metadata();
  const fw = height === 80 ? 128 : 76;
  const png = await sharp(path.join(ASSETS, f)).extract({ left: k * fw, top: 0, width: fw, height }).png().toBuffer();
  return { uri: 'data:image/png;base64,' + png.toString('base64'), w: fw, h: height, scene: height === 80 };
}

function html(c, fr, fontsCss) {
  const [, , kicker, title, line, acc] = c;
  // scenes fill a 640 x 400 window (x5, whole pixels); portraits stand at x6 on a tile of their own
  const pic = fr.scene
    ? `<img src="${fr.uri}" style="width:640px;height:400px">`
    : `<div class="tile"><img src="${fr.uri}" style="width:${fr.w * 6}px;height:${fr.h * 6}px"></div>`;
  return `<!doctype html><html><head><meta charset="utf-8"><style>${fontsCss}
*{box-sizing:border-box;margin:0}
body{width:1200px;height:630px;background:#10131C;color:#EDEFF2;font-family:'Titillium Web',system-ui,sans-serif;position:relative;overflow:hidden}
.col{position:absolute;left:56px;top:96px;bottom:64px;width:420px;display:flex;flex-direction:column}
.k{font:400 17px/1.3 'Ubuntu Mono',monospace;letter-spacing:.14em;text-transform:uppercase;color:${acc}}
.bar{width:54px;height:4px;background:${acc};margin:18px 0 22px;border-radius:2px}
h1{font-weight:700;font-size:78px;line-height:1.02;letter-spacing:-.015em}
p{font:italic 400 29px/1.2 'Instrument Serif',Georgia,serif;margin-top:18px;color:#D6DAE2}
.dom{margin-top:auto;font:400 17px 'Ubuntu Mono',monospace;letter-spacing:.06em;color:#9AA3B5}
.win{position:absolute;right:52px;top:115px;width:640px;height:400px;border-radius:14px;overflow:hidden;box-shadow:0 0 0 6px #232838,0 24px 60px rgba(0,0,0,.5)}
.win img{display:block;image-rendering:pixelated}
.tile{width:640px;height:400px;display:flex;align-items:flex-end;justify-content:center;background:radial-gradient(circle at 50% 42%,${acc}55,transparent 62%),#1B2033}
</style></head><body>
<div class="col"><span class="k">${esc(kicker)}</span><span class="bar"></span><h1>${esc(title)}</h1><p>${esc(line)}</p><span class="dom">gelastinta.com</span></div>
<div class="win">${pic}</div></body></html>`;
}

const { chromium } = await import(process.env.PLAYWRIGHT || 'playwright');
const fontsCss = arg('--fonts') ? fs.readFileSync(arg('--fonts'), 'utf8') : '';
const only = arg('--only') ? arg('--only').split(',') : Object.keys(CARDS);
fs.mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
for (const name of only) {
  const c = CARDS[name]; if (!c) { console.warn('no card', name); continue; }
  const fr = await frame(c[0], c[1]);
  await page.setContent(html(c, fr, fontsCss), { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  // shrink the title until its longest word fits the column, on at most two lines
  await page.evaluate(() => { const h = document.querySelector('h1'); let s = 78; while ((h.scrollWidth > h.clientWidth || h.offsetHeight > s * 1.03 * 2 + 2) && s > 40) { s -= 2; h.style.fontSize = s + 'px'; } });
  const png = await page.screenshot({ type: 'png' });
  await sharp(png).jpeg({ quality: 86, mozjpeg: true }).toFile(path.join(OUT, name + '.jpg'));
  console.log('  card', name);
}
await browser.close();
