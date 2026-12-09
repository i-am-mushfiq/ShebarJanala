'use strict';
// Render the Lucide icons used by the green slides (patch_v2.py, v2.4); pass names to render only those to assets/icons_green/<name>_<color>.png
const fs = require('fs'); const path = require('path');
const { lucide, close } = require('./icons');
const OUT = path.resolve(__dirname, '..', 'assets', 'icons_green');
const NAMES = ['LuSearch','LuMap','LuClipboardCheck','LuFolderOpen','LuShieldCheck','LuSparkles','LuUser','LuUsers','LuTrophy','LuAward','LuGlobe','LuMedal','LuLink2','LuMessageCircle','LuHeartHandshake','LuLandmark','LuHeartCrack','LuSmartphone','LuFlaskConical','LuRocket','LuCheck','LuX','LuPlus','LuCircleHelp','LuHandCoins','LuWallet','LuCalendar','LuHouse','LuPhone','LuBot','LuMessageCircleQuestion','LuUnlink','LuMic','LuListChecks','LuFileText','LuMapPin','LuScale','LuUndo2','LuFileX','LuLock','LuServer','LuDatabase','LuGitBranch','LuEye','LuEyeOff','LuKeyRound','LuNetwork','LuLayers','LuCloud','LuArchive','LuHash','LuRefreshCw','LuTimer','LuTarget','LuTrendingUp','LuInfo','LuCircleCheck','LuSplit','LuRoute'];
const ARGS = process.argv.slice(2); if (ARGS.length) NAMES.splice(0, NAMES.length, ...ARGS);
const COLORS = ['FFFFFF','2E7D4F','083F34','D38862','5CB87E'];
(async () => {
  for (const n of NAMES) for (const c of COLORS) {
    const uri = await lucide(n, c, 192);
    fs.writeFileSync(path.join(OUT, `${n}_${c}.png`), Buffer.from(uri.split(',')[1], 'base64'));
  }
  await close(); console.log('done');
})().catch(e => { console.error(e); process.exit(1); });
