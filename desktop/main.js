// Desktop shell: serves the static site from the app folder and shows it in one window.
const { app, BrowserWindow, Menu, protocol, session, shell } = require('electron');
const { mkdtempSync } = require('fs');
const fs = require('fs/promises');
const { tmpdir } = require('os');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const HOME = 'gloria://app/index.html';
// Up to version 1.0.1 the program was called Gloria Y33: saved builds and records stay in that folder.
app.setPath('userData', path.join(app.getPath('appData'), 'Gloria Y33'));
app.setAppUserModelId('io.github.j7frg25p2v-stack.gloria-y33');
const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.json': 'application/json', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.txt': 'text/plain; charset=utf-8',
};
const smoke = process.env.GLORIA_SMOKE;
let win = null;

// A real origin of its own: fetch(), modules and localStorage do not work from file://.
protocol.registerSchemesAsPrivileged([
  { scheme: 'gloria', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true } },
]);
app.commandLine.appendSwitch('force_high_performance_gpu');
if (smoke) {
  app.commandLine.appendSwitch('enable-unsafe-swiftshader');
  app.setPath('userData', mkdtempSync(path.join(tmpdir(), 'gloria-')));
}

async function serve(request) {
  const file = path.join(ROOT, decodeURIComponent(new URL(request.url).pathname));
  const type = TYPES[path.extname(file)];
  if (!type || !file.startsWith(ROOT + path.sep)) return new Response(null, { status: 404 });
  try {
    const body = await fs.readFile(file);
    return new Response(body, { headers: { 'content-type': type, 'content-length': String(body.length) } });
  } catch {
    return new Response(null, { status: 404 });
  }
}

const openOutside = url => { if (/^https:\/\//.test(url)) shell.openExternal(url); };

function open() {
  win = new BrowserWindow({
    width: 1440, height: 900, minWidth: 420, minHeight: 560,
    title: 'Don Drive', backgroundColor: '#0d0f0f', autoHideMenuBar: true, show: false,
  });
  win.once('ready-to-show', () => { if (!smoke) win.maximize(); win.show(); });
  win.on('closed', () => { win = null; });
  win.webContents.setWindowOpenHandler(({ url }) => { openOutside(url); return { action: 'deny' }; });
  win.webContents.on('will-navigate', (e, url) => { if (!url.startsWith('gloria://app/')) { e.preventDefault(); openOutside(url); } });
  win.webContents.on('before-input-event', (e, input) => {
    if (input.type === 'keyDown' && input.key === 'F11') { win.setFullScreen(!win.isFullScreen()); e.preventDefault(); }
  });
  win.on('page-title-updated', e => { e.preventDefault(); win.setTitle(`Don Drive ${app.getVersion()}`); });
  if (smoke) require('./smoke.js')(app, win, smoke);
  else require('./update.js')(win);
  win.loadURL(HOME);
}

if (!app.requestSingleInstanceLock()) app.quit();
else {
  app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
  app.on('window-all-closed', () => app.quit());
  app.whenReady().then(() => {
    if (process.platform !== 'darwin') Menu.setApplicationMenu(null);
    protocol.handle('gloria', serve);
    const allowed = new Set(['fullscreen', 'clipboard-sanitized-write', 'pointerLock']);
    session.defaultSession.setPermissionRequestHandler((_, permission, done) => done(allowed.has(permission)));
    open();
  });
}
