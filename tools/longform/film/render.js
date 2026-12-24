// node render.js FILM.html OUT.mp4 FIRST LAST : frames FIRST..LAST-1 (30 fps) of a code-drawn film, no sound.
// node render.js FILM.html PREFIX --at 1.5,20.2 : single frames as PREFIX<t>.jpg, for the review.
const {chromium} = require('playwright'), fs = require('fs'), {spawn} = require('child_process'), path = require('path');
(async () => {
  const [, , page, out, a, b] = process.argv;
  const br = await chromium.launch({args: ['--allow-file-access-from-files', '--no-sandbox']});
  const p = await br.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.resolve(page));
  await p.evaluate(() => window.ready);
  const shot = async t => Buffer.from((await p.evaluate(t => { draw(t); return c.toDataURL('image/jpeg', .93); }, t)).split(',')[1], 'base64');
  if (a === '--at') {
    for (const t of b.split(',')) fs.writeFileSync(`${out}${t}.jpg`, await shot(+t));
  } else {
    const f = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
      '-vf', 'scale=1920:1080:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast',
      '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], {stdio: ['pipe', 'inherit', 'inherit']});
    const done = new Promise((ok, no) => f.on('close', c => c ? no(new Error('ffmpeg ' + c)) : ok()));
    for (let i = +a; i < +b; i++)
      if (!f.stdin.write(await shot(i / 30))) await new Promise(r => f.stdin.once('drain', r));
    f.stdin.end();
    await done;
  }
  await br.close();
  if (errs.length) throw new Error(errs[0]);
})().catch(e => { console.error(e); process.exit(1); });
