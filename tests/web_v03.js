// v0.3 phone test (written for v0.3.0-demo; used for v0.3.0) (390x844, DPR 2, touch): first-load time and size, the rendered menu, the method cards
// with their vignettes, mid-game with the tower at ~40%, a full level-1 game to the end, network requests.
// Mode "l2" plays level 2 until the lateral towers rise (screenshot) instead of a full level-1 game.
// Usage: node tests/web_v03.js <url> <outdir> [win|l2]. Needs playwright-core (NODE_PATH) and a system chromium.
const { chromium } = require('playwright-core');
const fs = require('fs');
const [url, out, mode = 'win'] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/chromium',
    args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true,
    hasTouch: true, acceptDownloads: true, locale: 'en-GB' });
  const page = await ctx.newPage();
  const requests = [];
  page.on('request', (r) => requests.push(r.url()));
  page.on('console', (m) => { if (m.type() === 'error' || m.text().includes('ERROR')) console.log('console:', m.text()); });
  const t0 = Date.now();
  await page.goto(url + '?autotest', { waitUntil: 'load' });
  const tLoad = (Date.now() - t0) / 1000;
  await page.waitForFunction(() => typeof window.nuraghe_probe === 'function', null, { timeout: 180000 });
  const tReady = (Date.now() - t0) / 1000;
  const res = await page.evaluate(() => performance.getEntriesByType('resource').concat(performance.getEntriesByType('navigation'))
    .map((e) => ({ n: e.name.split('/').pop(), enc: e.encodedBodySize, dec: e.decodedBodySize })));
  const enc = res.reduce((a, e) => a + (e.enc || 0), 0);
  console.log(`first load: page 'load' ${tLoad.toFixed(1)} s, game ready (menu up) ${tReady.toFixed(1)} s; ` +
    `transferred ${(enc / 1e6).toFixed(1)} MB in ${res.length} files`);
  console.log('files', JSON.stringify(res.filter((e) => e.enc > 100000)));
  const dpr = await page.evaluate(() => window.devicePixelRatio);
  async function probe() {
    await page.evaluate(() => window.nuraghe_probe());
    return JSON.parse(await page.evaluate(() => window.nuraghe_out));
  }
  async function find(text, nth) {
    const p = await probe();
    let bs = p.buttons.filter((b) => b.text === text);
    if (bs.length <= nth) bs = p.buttons.filter((b) => b.text.startsWith(text));
    return bs.length > nth ? bs[nth] : null;
  }
  async function tap(text, nth = 0) {
    let b = await find(text, nth);
    if (!b) return false;
    for (let k = 0; k < 12 && (b.y / dpr > 820 || b.y / dpr < 20); k++) {   // scroll the page until it is on screen
      await page.mouse.move(195, 420);
      await page.mouse.wheel(0, b.y / dpr > 820 ? 300 : -300);
      await sleep(300);
      b = await find(text, nth);
    }
    await page.touchscreen.tap(b.x / dpr, b.y / dpr);
    await sleep(350);
    return true;
  }
  const shot = async (name) => { await sleep(600); await page.screenshot({ path: `${out}/${name}.png` }); console.log('shot', name); };
  await sleep(1500);
  const L2 = mode === 'l2';
  if (!L2) await shot('01_menu');
  await tap(L2 ? 'Level 2' : 'Level 1');
  await tap('Next');
  if (!L2) await shot('02_choose_quarry_vignettes');
  await tap('Choose', 0);                        // near quarry
  if (!L2) await shot('03_choose_haul_vignettes');
  await tap('Choose', 1);                        // rollers
  if (!L2) await shot('04_choose_lift_vignettes');
  if (!L2) { await page.mouse.move(195, 420); await page.mouse.wheel(0, 900); await shot('05_choose_lift_ramp_pulley'); }
  await tap('Choose', 1);                        // stair
  await tap('Start building');
  await tap('x1'); await tap('x2');
  for (let k = 0; k < 6; k++) await tap('+1');
  let midShot = false, earlyShot = false, lastAsk = -10, done = false, slowed = false;
  for (let i = 0; i < 6000; i++) {
    const p = await probe();
    const s = p.state;
    const texts = p.buttons.map((b) => b.text);
    if (texts.includes('Try other choices')) break;
    if (texts.includes('Send them builders')) { await tap('Send them builders'); continue; }
    if (texts.includes('Start building')) { await tap('Start building'); continue; }
    if (texts.includes('OK')) { await tap('OK'); continue; }
    if (s.builders < (L2 ? 44 : 16) && !s.modal && s.stores > 300) { await tap('+5'); }
    if (!earlyShot && !L2 && s.progress >= 0.13 && !s.modal) {
      await tap('Pause'); const pc = await probe();
      if (!pc.state.modal) { await shot('06_game_tower_13pct'); earlyShot = true; }
      await tap('Play'); continue;
    }
    const target = L2 ? 0.62 : 0.39;
    if (!slowed && !midShot && s.progress >= target - 0.1 && !s.modal) { await tap('x4'); slowed = true; continue; }  // x4 -> x1
    if (!midShot && s.progress >= target && !s.modal) {
      await tap('Pause'); const pc = await probe();
      if (!pc.state.modal) {
        await sleep(1500);                         // let the crossfade finish
        await shot(L2 ? '20_level2_laterals_rising' : '07_midgame_tower_40pct'); midShot = true;
        console.log('mid-game at day', pc.state.day, 'built', (pc.state.progress * 100).toFixed(1) + '%');
        if (L2) { done = true; break; }
      }
      await tap('Play');
      if (slowed) { await tap('x1'); await tap('x2'); }                  // back to x4
      continue;
    }
    if (!s.modal && s.day - lastAsk >= 1) {
      lastAsk = s.day;
      await tap('Ask a village');
      const p2 = await probe();
      if (p2.buttons.some((b) => b.text === 'Ask')) await tap('Ask'); else await tap('Close');
      continue;
    }
    await sleep(200);
    if (i % 25 === 0) console.log('day', s.day, 'built', (s.progress * 100).toFixed(0), 'stores', Math.round(s.stores), 'builders', s.builders);
  }
  if (!L2) {
    await sleep(800);
    await shot('08_end');
    await page.mouse.move(195, 600); await page.mouse.wheel(0, 1400); await sleep(800);
    await shot('09_end_strategy');
    const p = await probe();
    fs.writeFileSync(`${out}/strategy_v03.json`, p.record);
    const rec = JSON.parse(p.record);
    console.log('result', rec.outcome.result, 'days', rec.outcome.working_days, 'built', rec.outcome.share_built,
      'version', rec.game_version);
  }
  const base = url.replace(/\/[^/]*$/, '');
  const ext = requests.filter((u) => !u.startsWith(base));
  console.log('requests', requests.length, 'non-local', ext.length, ext.slice(0, 5));
  const storage = await page.evaluate(async () => ({ cookies: document.cookie, ls: localStorage.length,
    caches: (await caches.keys()) }));
  console.log('storage', JSON.stringify(storage));
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
