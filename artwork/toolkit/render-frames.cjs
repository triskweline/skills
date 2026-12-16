const fs = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');

const scale = 2;

async function renderFrames() {
  const css = await fs.readFile(path.join(__dirname, 'plaque.css'), 'utf8');
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: 490, height: 260 }, deviceScaleFactor: scale });
    const output = path.join(__dirname, 'frames');
    await fs.mkdir(output, { recursive: true });

    for (const variant of ['index', 'heading']) {
      await page.setContent(`<style>${css}</style>
        <div class="plaque ${variant}"><div class="art"></div><div class="label"></div></div>
        <canvas hidden></canvas>`);
      const plaque = page.locator('.plaque');
      const art = page.locator('.art');
      const slot = await art.boundingBox();
      const bounds = await plaque.boundingBox();
      const label = await page.locator('.label').boundingBox();
      const base = await plaque.screenshot({ omitBackground: true });
      // Capture the art-window bevel in isolation so it can sit over a new illustration.
      await page.addStyleTag({ content: `
        .plaque { background: none; box-shadow: none; border-color: transparent; }
        .label { border-color: transparent !important; }
      ` });
      const bevel = await plaque.screenshot({ omitBackground: true });
      const frame = await page.evaluate(async ({ variant, scale, slot, bounds, label, base, bevel }) => {
        const canvas = document.querySelector('canvas');
        canvas.width = bounds.width * scale;
        canvas.height = bounds.height * scale;
        const ctx = canvas.getContext('2d');
        ctx.scale(scale, scale);

        const load = async encoded => {
          const image = new Image();
          image.src = `data:image/png;base64,${encoded}`;
          await image.decode();
          return image;
        };

        ctx.drawImage(await load(base), 0, 0, bounds.width, bounds.height);
        ctx.globalCompositeOperation = 'destination-out';
        ctx.beginPath();
        ctx.roundRect(slot.x, slot.y, slot.width, slot.height, variant === 'index' ? [3, 0, 0, 3] : [4, 4, 0, 0]);
        ctx.fill();
        ctx.globalCompositeOperation = 'source-over';
        ctx.drawImage(await load(bevel), 0, 0, bounds.width, bounds.height);

        if (variant === 'index') {
          const x = label.x + label.width - 13;
          const y = label.y + label.height / 2;
          ctx.fillStyle = '#b6985b';
          ctx.beginPath();
          ctx.moveTo(x, y - 3);
          ctx.lineTo(x + 3, y);
          ctx.lineTo(x, y + 3);
          ctx.lineTo(x - 3, y);
          ctx.closePath();
          ctx.fill();
        }
        return canvas.toDataURL('image/png').split(',')[1];
      }, { variant, scale, slot, bounds, label, base: base.toString('base64'), bevel: bevel.toString('base64') });

      await fs.writeFile(path.join(output, `${variant}-frame.png`), Buffer.from(frame, 'base64'));
    }
    process.stdout.write('Rendered both blank frames.\n');
  } finally {
    await browser.close();
  }
}

renderFrames().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
