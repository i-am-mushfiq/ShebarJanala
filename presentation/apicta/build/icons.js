'use strict';
// Renders Lucide icons (react-icons/lu) and Simple Icons marks to PNG data URIs through headless Chromium.
// (sharp's native module is blocked by Windows Application Control on this machine.)
const React = require('react');
const ReactDOMServer = require('react-dom/server');
const lu = require('react-icons/lu');
const si = require('simple-icons');
const { chromium } = require('playwright-core');
const CHROME = 'C:/Users/TL-77057/AppData/Local/ms-playwright/chromium-1208/chrome-win64/chrome.exe';

let browser = null; let page = null;
async function getPage() {
  if (!page) { browser = await chromium.launch({ executablePath: CHROME }); page = await browser.newPage({ deviceScaleFactor: 1 }); }
  return page;
}
async function rasterise(svg) {
  const p = await getPage();
  await p.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
  const buf = await p.locator('svg').first().screenshot({ omitBackground: true });
  return 'image/png;base64,' + buf.toString('base64');
}
const cache = {};
async function lucide(name, color, size = 192) {
  const key = `lu:${name}:${color}`; if (cache[key]) return cache[key];
  const Comp = lu[name] || lu.LuCircle;
  if (!lu[name]) console.warn('missing lucide icon', name);
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: '#' + color, size, strokeWidth: 1.7 }));
  return (cache[key] = await rasterise(svg));
}
async function brand(slug, color, size = 192) {
  const key = `si:${slug}:${color}`; if (cache[key]) return cache[key];
  const ic = si[slug]; if (!ic) throw new Error('missing simple icon ' + slug);
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="${size}" height="${size}"><path fill="#${color}" d="${ic.path}"/></svg>`;
  return (cache[key] = { data: await rasterise(svg), title: ic.title, slug });
}
async function close() { if (browser) await browser.close(); browser = null; page = null; }
module.exports = { lucide, brand, close };
