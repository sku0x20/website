import { readFileSync, writeFileSync, mkdirSync, copyFileSync, readdirSync } from 'node:fs';

const SRC = process.argv[2] ?? '../../extras/fiction';
const SLUG = 'strictly-off-the-clock';

const episodes = readdirSync(`${SRC}/output`)
    .filter((d) => /^ep\d+$/.test(d))
    .sort()
    .map((dir) => {
        const n = Number(dir.slice(2));
        const strip = `${SRC}/output/${dir}/strip.png`;
        const png = readFileSync(strip);
        const heading = readFileSync(`${SRC}/${SLUG}/episodes/${dir}.md`, 'utf8').split('\n')[0];
        const outDir = `public/${SLUG}/ep${n}`;
        mkdirSync(outDir, { recursive: true });
        copyFileSync(strip, `${outDir}/strip.png`);
        return {
            n,
            title: heading.split('—')[1].trim(),
            // PNG IHDR: width and height live at bytes 16-23
            width: png.readUInt32BE(16),
            height: png.readUInt32BE(20),
        };
    });

copyFileSync(`${SRC}/output/cover/cover_poster.png`, `public/${SLUG}/cover.png`);

mkdirSync('src/data', { recursive: true });
writeFileSync(`src/data/${SLUG}.json`, JSON.stringify(episodes, null, 4) + '\n');
console.log(episodes.map((e) => `ep${e.n}: ${e.title}`).join('\n'));
