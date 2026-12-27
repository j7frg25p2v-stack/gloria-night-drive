// Start-up check of the built app: GLORIA_SMOKE=<folder for screenshots>.
// Opens the photo and the 3D view, resets the graphics card, drives off, then exits 0 or 1.
const fs = require('fs');
const path = require('path');

const IDLE = "window.ready&&document.getElementById('load').classList.contains('off')";
const DRIVE = "document.body.dataset.drive==='1'&&" + IDLE;

module.exports = (app, win, out) => {
  const errors = [];
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  // The page may reload itself after a reset of the graphics card, so a lost call is not an error.
  const js = code => win.webContents.executeJavaScript(code, true).catch(() => null);
  // Does the action and waits for the condition. If the page was reloaded meanwhile, does the action again.
  const step = async (name, action, condition, ms = 150000) => {
    const mark = JSON.stringify(name);
    for (const end = Date.now() + ms; Date.now() < end; await sleep(500)) {
      if (await js(`window.ready&&window.__step!==${mark}&&(window.__step=${mark},true)`)) await js(action);
      else if (await js(`window.__step===${mark}&&(${condition})`)) return console.log('ok:', name);
    }
    throw new Error('timed out: ' + name);
  };
  // Waits for a few drawn frames and saves the window. A flat dark picture is a loader or a blank canvas. `part` leaves out the side panel.
  const shot = async (name, part, ms = 90000) => {
    for (const end = Date.now() + ms; ; await sleep(1000)) {
      await js('new Promise(r=>{let n=0;const f=()=>++n>5?r():requestAnimationFrame(f);f()})');
      const image = await win.webContents.capturePage(), px = image.toBitmap(), { width, height } = image.getSize();
      const stride = px.length / height, dot = px.length / (width * height);
      let drawn = 0, all = 0;
      for (let y = Math.round(height * .2); y < height * .8; y += 7) for (let x = 20; x < width * part; x += 7, all++) {
        const i = Math.round(y * stride + x * dot);
        if (px[i] + px[i + 1] + px[i + 2] > 90) drawn++;
      }
      fs.writeFileSync(path.join(out, name + '.png'), image.toPNG());
      const share = Math.round(100 * drawn / all);
      if (share >= 20) return console.log(`ok: picture ${name}, ${share}% drawn`);
      if (Date.now() > end) throw new Error(`blank picture: ${name}, ${share}% drawn`);
    }
  };
  const end = code => { for (const e of errors) console.log('error:', e); console.log(code ? 'SMOKE FAILED' : 'SMOKE PASSED'); app.exit(code); };

  win.webContents.on('console-message', e => { if (e.level === 'error' && !/fonts\.g/.test(e.message)) errors.push(e.message); });
  win.webContents.on('render-process-gone', (_, d) => { errors.push('renderer gone: ' + d.reason); end(1); });
  win.webContents.once('did-finish-load', async () => {
    try {
      fs.mkdirSync(out, { recursive: true });
      await step('photo', '0', IDLE + "&&document.getElementById('pc').width>300");
      await shot('photo', .6);
      await step('3d', "document.querySelector('#m [data-m=\"3d\"]').click()", IDLE);
      await shot('3d', .6);
      await js("(()=>{const x=document.getElementById('c').getContext('webgl2').getExtension('WEBGL_lose_context');window.ready=0;x.loseContext();setTimeout(()=>x.restoreContext(),500)})()");
      await step('graphics reset', '0', IDLE + "&&__app.st.mode==='3d'");
      await shot('reset', .6);
      win.setMinimumSize(1, 1); win.setSize(640, 420); // machines without a graphics card draw slowly
      await step('drive menu', "document.getElementById('go').click()", DRIVE + "&&!!document.getElementById('s-go')");
      await shot('drive', 1);
      await step('car moves', "document.getElementById('s-go').click();setTimeout(()=>dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW'})),1000)", "+document.getElementById('h-s').textContent>=5");
      await shot('moving', 1);
      end(errors.length ? 1 : 0);
    } catch (e) { errors.push(String(e && e.message || e)); await shot('failed', 1, 0).catch(() => {}); end(1); }
  });
};
