const fs = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');

const toolkit = __dirname;
// One folder per skill holds its art (index-art.png, heading-art.png) and the plaques rendered from it.
const plaques = path.join(toolkit, '..', 'plaques');
const scale = 2;

async function render() {
  const args = process.argv.slice(2);
  const variants = args.includes('--heading-only') ? ['heading'] : ['index', 'heading'];
  const selection = args.filter(arg => arg !== '--heading-only');
  const skills = selection.length ? [...new Set(selection)] : (await fs.readdir(plaques, { withFileTypes: true })).filter(entry => entry.isDirectory()).map(entry => entry.name).sort();
  for (const skill of skills) {
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(skill)) throw new Error(`Invalid skill name: ${skill}`);
  }

  const css = await fs.readFile(path.join(toolkit, 'plaque.css'), 'utf8');
  const frames = {};
  for (const variant of variants) {
    const png = await fs.readFile(path.join(toolkit, 'frames', `${variant}-frame.png`));
    frames[variant] = `data:image/png;base64,${png.toString('base64')}`;
  }
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: 490, height: 260 }, deviceScaleFactor: scale });
    await page.setContent(`<style>${css}
      .plaque { background: none; box-shadow: none; border-color: transparent; }
      .art { box-shadow: none; }
      .label { z-index: 1; border-color: transparent !important; }
      .frame { position: absolute; top: 0; left: 0; height: auto; }
      </style><div class="plaque"><div class="art"></div><img class="frame" alt=""><div class="label"><canvas></canvas></div></div>`);
    const fontAvailable = await page.evaluate(async () => {
      const font = new FontFace('Plaque', 'local("Liberation Mono Bold"), local("LiberationMono-Bold")', { weight: '700' });
      try {
        document.fonts.add(await font.load());
        return true;
      } catch {
        return false;
      }
    });
    if (!fontAvailable) {
      throw new Error('Liberation Mono Bold is required. Install it on this machine and retry. The renderer does not use a substitute font.');
    }
    let sourceID = 0;
    for (const skill of skills) {
      const dir = path.join(plaques, skill);
      for (const variant of variants) {
        const artPath = path.join(dir, `${variant}-art.png`);
        const file = await fs.readFile(artPath).catch(() => {
          throw new Error(`Missing art: ${path.relative(process.cwd(), artPath)}`);
        });
        sourceID += 1;
        await page.evaluate(async ({ id, uri }) => {
          const img = new Image();
          img.src = URL.createObjectURL(await (await fetch(uri)).blob());
          await img.decode();
          document.documentElement.style.setProperty(`--art-${id}`, `url("${img.src}")`);
          window.artSizes ??= [];
          window.artSizes[id] = [img.naturalWidth, img.naturalHeight];
        }, { id: sourceID, uri: `data:image/png;base64,${file.toString('base64')}` });
        await page.evaluate(drawPlaque, { skill, variant, sourceID, scale, frame: frames[variant] });
        const png = await page.locator('.plaque').screenshot({ omitBackground: true });
        const expected = variant === 'index' ? [700, 100] : [936, 488];
        if (png.readUInt32BE(16) !== expected[0] || png.readUInt32BE(20) !== expected[1]) {
          throw new Error(`Unexpected PNG size for ${skill}/${variant}`);
        }
        await fs.writeFile(path.join(dir, `${variant}.png`), png);
      }
    }
    process.stdout.write(`Rendered ${skills.length * variants.length} plaques.\n`);
  } finally {
    await browser.close();
  }
}

async function drawPlaque({ skill, variant, sourceID, scale, frame }) {
  const plaque = document.querySelector('.plaque');
  const art = plaque.querySelector('.art');
  const label = plaque.querySelector('.label');
  const canvas = label.querySelector('canvas');
  plaque.className = `plaque ${variant}`;
  const frameImage = plaque.querySelector('.frame');
  frameImage.src = frame;
  await frameImage.decode();
  if (frameImage.naturalWidth !== plaque.offsetWidth * scale || frameImage.naturalHeight !== plaque.offsetHeight * scale) {
    throw new Error(`The ${variant} frame dimensions do not match the plaque layout`);
  }
  frameImage.style.width = `${plaque.offsetWidth}px`;

  // Fill the art window from the center of the whole image, cropping what doesn't fit its aspect ratio.
  const [w, h] = window.artSizes[sourceID];
  const artBox = art.getBoundingClientRect();
  const cover = Math.max(artBox.width / w, artBox.height / h);
  if (variant === 'heading' && cover * scale > 1.00001) {
    throw new Error(`Heading art for /${skill} is too small. It must cover at least ${artBox.width * scale} × ${artBox.height * scale} px.`);
  }
  art.style.backgroundImage = `var(--art-${sourceID})`;
  art.style.backgroundSize = `${w * cover}px ${h * cover}px`;
  art.style.backgroundPosition = `${-(w * cover - artBox.width) / 2}px ${-(h * cover - artBox.height) / 2}px`;

  const small = variant === 'index';
  const width = label.clientWidth;
  const height = label.clientHeight;
  canvas.width = width * scale;
  canvas.height = height * scale;
  const ctx = canvas.getContext('2d');
  ctx.scale(scale, scale);
  ctx.textBaseline = 'alphabetic';
  ctx.letterSpacing = small ? '0px' : '-0.44px';
  const name = `/${skill}`;
  // The small label leaves room for its inset on the left and the frame's diamond on the right.
  const maxWidth = small ? width - 36 : width - 58;
  let fontSize = small ? 18 : 25;
  ctx.font = `700 ${fontSize}px Plaque`;
  while (ctx.measureText(name).width > maxWidth && fontSize > (small ? 15 : 20)) {
    fontSize -= .25;
    ctx.font = `700 ${fontSize}px Plaque`;
  }
  const ink = ctx.measureText(name);
  if (ink.width > maxWidth) throw new Error(`Label is too long to render legibly: ${name}`);

  let baseline = (height + ink.actualBoundingBoxAscent - ink.actualBoundingBoxDescent) / 2;
  const frameStyle = getComputedStyle(plaque);
  // The colored nameplate continues below the label element, down to the inner brass trim.
  const bottomBand = small ? 0 : parseFloat(frameStyle.paddingBottom) - parseFloat(frameStyle.getPropertyValue('--inner-frame-trim'));
  const centerY = (height + bottomBand) / 2;
  const inkWidth = ink.actualBoundingBoxLeft + ink.actualBoundingBoxRight;
  const textStart = small ? 12 : (width - inkWidth) / 2 + ink.actualBoundingBoxLeft;
  if (!small) {
    // Tall letters and the slash can skew the bounds. Center the painted ink instead.
    ctx.fillText(name, textStart, baseline);
    const { data } = ctx.getImageData(0, 0, canvas.width, canvas.height);
    let alpha = 0;
    let weightedY = 0;
    for (let row = 0; row < canvas.height; row += 1) {
      let rowAlpha = 0;
      const rowEnd = (row + 1) * canvas.width * 4;
      for (let channel = row * canvas.width * 4 + 3; channel < rowEnd; channel += 4) {
        rowAlpha += data[channel];
      }
      alpha += rowAlpha;
      weightedY += rowAlpha * (row + 0.5);
    }
    if (alpha === 0) throw new Error(`Could not measure the heading label for ${name}`);
    baseline += centerY - weightedY / (alpha * scale);
    ctx.clearRect(0, 0, width, height);
  }
  ctx.fillStyle = '#b6985b';
  if (!small) {
    diamond(textStart - ink.actualBoundingBoxLeft - 15, centerY, 4);
    diamond(textStart + ink.actualBoundingBoxRight + 15, centerY, 4);
  }
  ctx.fillStyle = small ? '#f8eccf' : '#fae9c7';
  ctx.shadowColor = '#111a';
  ctx.shadowBlur = small ? 3 : 4;
  ctx.fillText(name, textStart, baseline);

  function diamond(x, y, radius) {
    ctx.beginPath();
    ctx.moveTo(x, y - radius);
    ctx.lineTo(x + radius, y);
    ctx.lineTo(x, y + radius);
    ctx.lineTo(x - radius, y);
    ctx.closePath();
    ctx.fill();
  }
}

render().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
