import { build } from 'esbuild';
import { readFile, writeFile } from 'node:fs/promises';

const fontDir = 'node_modules/@fontsource/cormorant-garamond';
const [template, css, face, fontLicense, engineLicense, bundle] = await Promise.all([
  readFile('src/page.html', 'utf8'),
  readFile('src/style.css', 'utf8'),
  readFile(fontDir + '/files/cormorant-garamond-latin-600-italic.woff2'),
  readFile(fontDir + '/LICENSE', 'utf8'),
  readFile('node_modules/three/LICENSE', 'utf8'),
  build({
    entryPoints: ['src/main.js'],
    bundle: true,
    format: 'iife',
    target: 'es2020',
    write: false,
    loader: { '.webp': 'dataurl' },
    minify: true,
    legalComments: 'inline',
  }),
]);

const licenses = [engineLicense, fontLicense].join('\n').replaceAll('-->', '-- >');
const page = template
  .replace('/* styles */', () => css.replace('FONT_DATA', face.toString('base64')))
  .replace('/* bundle */', () => bundle.outputFiles[0].text.replace(/<\/script/gi, '<\\/script'))
  .replace('<!-- notices -->', () => '<!--\n' + licenses + '\n-->');
const html = page.replace(/[ \t]+$/gm, '');
await writeFile('index.html', html);
console.log('Standalone index.html • ' + Math.round(Buffer.byteLength(html) / 1024) + ' KiB');
