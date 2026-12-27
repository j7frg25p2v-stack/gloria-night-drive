// Start-up check of the built app: GLORIA_SMOKE=<folder for screenshots>. Opens the photo, the 3D view and the drive menu, then exits 0 or 1.
const fs = require('fs');
const path = require('path');

module.exports = (app, win, out) => {
  const errors = [];
  const js = code => win.webContents.executeJavaScript(code, true);
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const until = async (what, code, ms = 150000) => {
    for (const end = Date.now() + ms; Date.now() < end; await sleep(500)) if (await js(code)) return console.log('ok:', what);
    throw new Error('timed out: ' + what);
  };
  const shot = async name => fs.writeFileSync(path.join(out, name + '.png'), (await win.webContents.capturePage()).toPNG());
  const end = code => { for (const e of errors) console.log('error:', e); console.log(code ? 'SMOKE FAILED' : 'SMOKE PASSED'); app.exit(code); };

  win.webContents.on('console-message', e => { if (e.level === 'error' && !/fonts\.g/.test(e.message)) errors.push(e.message); });
  win.webContents.on('render-process-gone', (_, d) => { errors.push('renderer gone: ' + d.reason); end(1); });
  win.webContents.once('did-finish-load', async () => {
    try {
      fs.mkdirSync(out, { recursive: true });
      const idle = "document.getElementById('load').classList.contains('off')";
      await until('photo', idle + "&&document.getElementById('pc').width>300");
      await sleep(1500); await shot('photo');
      await js("document.querySelector('#m [data-m=\"3d\"]').click()");
      await sleep(3000); await until('3d', idle); await sleep(3000); await shot('3d');
      await js("document.getElementById('go').click()");
      await until('drive menu', "document.body.dataset.drive==='1'&&" + idle + "&&!!document.getElementById('s-go')");
      await sleep(3000); await shot('drive');
      end(errors.length ? 1 : 0);
    } catch (e) { errors.push(String(e && e.message || e)); await shot('failed').catch(() => {}); end(1); }
  });
};
