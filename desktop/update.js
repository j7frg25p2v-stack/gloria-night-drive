// New versions come from the Releases page of the repository.
// Windows: downloads quietly and installs when the program is closed. Mac and Linux need a paid signature or a password for that, so they offer the download page.
const { app, dialog, net, Notification, shell } = require('electron');

// release.yml writes the current address of the repository here, so it can be renamed.
const { homepage } = require('../package.json');
const RELEASES = homepage + '/releases/latest';
const LATEST = homepage.replace('https://github.com/', 'https://api.github.com/repos/') + '/releases/latest';
const EVERY = 4 * 60 * 60 * 1000;
let told = null;

const newer = (a, b) => {
  const [x, y] = [a, b].map(v => v.replace(/^v/, '').split('.').map(Number));
  for (let i = 0; i < 3; i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0);
  return false;
};

async function install() {
  const { autoUpdater } = require('electron-updater');
  const feed = process.env.GLORIA_FEED; // the update test in release.yml
  if (feed) autoUpdater.setFeedURL({ provider: 'generic', url: feed });
  const found = await autoUpdater.checkForUpdates();
  if (!found?.downloadPromise) return;
  await found.downloadPromise;
  const version = found.updateInfo.version;
  if (feed) return app.quit();
  if (told === version) return;
  told = version;
  new Notification({ title: 'Gloria Y33', body: `Версия ${version} скачана и установится, когда ты закроешь программу.` }).show();
}

async function offer(win) {
  const answer = await net.fetch(LATEST, { headers: { accept: 'application/vnd.github+json' } });
  if (!answer.ok) return;
  const version = String((await answer.json()).tag_name).replace(/^v/, '');
  if (!newer(version, app.getVersion()) || told === version || win.isDestroyed()) return;
  told = version;
  const { response } = await dialog.showMessageBox(win, {
    type: 'info', title: 'Gloria Y33', message: `Вышла версия ${version}`, detail: `У тебя установлена ${app.getVersion()}.`,
    buttons: ['Скачать', 'Позже'], defaultId: 0, cancelId: 1,
  });
  if (response === 0) shell.openExternal(RELEASES);
}

module.exports = win => {
  if (!app.isPackaged) return;
  // No internet or no release yet is normal: the next check will find it.
  const check = () => (process.platform === 'win32' ? install() : offer(win)).catch(e => console.log('update check:', e.message));
  check();
  setInterval(check, EVERY);
};
module.exports.newer = newer;
