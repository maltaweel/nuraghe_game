// v0.2 phone test: screenshots of the changes (menu with version, oxen card with the GAME RULE chip, mid-game
// haul label, refusal and per-village trust) on far quarry + oxen + stair, played with help.
// Usage: node tests/web_v02.js <url> <outdir>. Needs playwright-core (NODE_PATH) and a system chromium.
const { chromium } = require('playwright-core');
const fs = require('fs');
const [url, out] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/chromium',
    args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true,
    hasTouch: true, locale: 'en-GB' });
  const page = await ctx.newPage();
  const requests = [];
  page.on('request', (r) => requests.push(r.url()));
  page.on('console', (m) => { if (m.type() === 'error' || m.text().includes('ERROR')) console.log('console:', m.text()); });
  await page.goto(url + '?autotest', { waitUntil: 'load' });
  await page.waitForFunction(() => typeof window.nuraghe_probe === 'function', null, { timeout: 120000 });
  const dpr = await page.evaluate(() => window.devicePixelRatio);
  async function probe() {
    await page.evaluate(() => window.nuraghe_probe());
    return JSON.parse(await page.evaluate(() => window.nuraghe_out));
  }
  async function tap(text, nth = 0) {
    const p = await probe();
    let bs = p.buttons.filter((b) => b.text === text);
    if (bs.length <= nth) bs = p.buttons.filter((b) => b.text.startsWith(text));
    if (bs.length <= nth) return false;
    await page.touchscreen.tap(bs[nth].x / dpr, bs[nth].y / dpr);
    await sleep(350);
    return true;
  }
  const shot = async (name) => { await sleep(500); await page.screenshot({ path: `${out}/${name}.png` }); console.log('shot', name); };
  await sleep(1500);
  await shot('01_menu_v020');
  await tap('Level 1'); await tap('Next');
  await tap('Choose', 1);                       // far quarry
  await shot('02_choose_haul_oxen_card');
  await tap('Source', 2); await shot('03_oxen_source_card_game_rule'); await tap('Close');
  await tap('Choose', 2);                       // oxen
  await tap('Choose', 1);                       // stair
  await tap('Start building');
  await tap('x1');                              // x2
  for (let k = 0; k < 2; k++) await tap('+5');  // builders to 16 (start 10)
  for (let k = 0; k < 4; k++) await tap('+1', 1); // ox teams to 6 (start 2); 2nd stepper's +1
  let midShot = false, refused = false, standShot = false, lastAsk = -10;
  for (let i = 0; i < 4000; i++) {
    const p = await probe();
    const s = p.state;
    const texts = p.buttons.map((b) => b.text);
    if (texts.includes('Try other choices')) break;
    if (texts.includes('Send them builders')) {
      const v = s.pending_village;
      if (!refused && v >= 0 && s.helped_me[v]) {
        await shot('05_request_from_village_that_helped');
        console.log('trust before refusal', JSON.stringify(s.trust), 'village', v);
        await tap('Refuse'); refused = true;
        const p2 = await probe();
        console.log('trust after refusal ', JSON.stringify(p2.state.trust));
        await tap('Ask a village');
        await shot('06_standing_after_refusal');
        await tap('Close');
      } else {
        await tap('Send them builders');
      }
      continue;
    }
    if (texts.includes('Start building')) { await tap('Start building'); continue; }
    if (texts.includes('OK')) { await tap('OK'); continue; }
    if (s.builders < 16 && !s.modal && s.stores > 300) { await tap('+5'); }
    if (!midShot && s.day >= 45 && !s.modal) {
      await tap('Pause'); const pc = await probe();
      if (!pc.state.modal) { await shot('04_midgame_haul_label_1km'); midShot = true; }
      await tap('Play'); continue;
    }
    if (!s.modal && s.day - lastAsk >= 1) {
      lastAsk = s.day;
      await tap('Ask a village');
      const p2 = await probe();
      if (p2.buttons.some((b) => b.text === 'Ask')) await tap('Ask'); else await tap('Close');
      continue;
    }
    await sleep(200);
    if (i % 25 === 0) console.log('day', s.day, 'built', (s.progress * 100).toFixed(0), 'stores', Math.round(s.stores), 'builders', s.builders, 'oxen', s.yokes);
  }
  await sleep(800);
  await shot('07_end');
  const p = await probe();
  fs.writeFileSync(`${out}/strategy_v02.json`, p.record);
  const rec = JSON.parse(p.record);
  const base = url.replace(/\/[^/]*$/, '');
  const ext = requests.filter((u) => !u.startsWith(base));
  console.log('result', rec.outcome.result, 'days', rec.outcome.working_days, 'built', rec.outcome.share_built,
    'version', rec.game_version, 'requests', requests.length, 'non-local', ext.length, ext.slice(0, 5));
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
