// Monta a pagina leve do jogo: node monta.js PASTA_EXPORTADA_DA_GODOT PASTA_DE_SAIDA. O motor sai comprimido em brotli.
// Falta copiar para a saida, do pacote npm brotli-dec-wasm: pkg/brotli_dec_wasm.js como abre.js e pkg/brotli_dec_wasm_bg.wasm como abre.bin.
const z = require('zlib'), f = require('fs'), c = z.constants, [, , E, S] = process.argv, t = n => f.statSync(n).size;
f.writeFileSync(`${S}/motor.bin`, z.brotliCompressSync(f.readFileSync(`${E}/index.wasm`), { params: { [c.BROTLI_PARAM_QUALITY]: 11, [c.BROTLI_PARAM_LGWIN]: 24 } }));
for (const n of ['index.js', 'index.pck', 'index.audio.worklet.js', 'index.audio.position.worklet.js']) f.copyFileSync(`${E}/${n}`, `${S}/${n}`);
f.copyFileSync(`${__dirname}/abre_fora.js`, `${S}/abre_fora.js`);
const P = { TAMMOTOR: t(`${S}/motor.bin`), TAMPCK: t(`${S}/index.pck`), TAMABRE: t(`${S}/abre.bin`), TAMWASM: t(`${E}/index.wasm`) };
f.writeFileSync(`${S}/index.html`, f.readFileSync(`${__dirname}/index.html`, 'utf8').replace(/TAM[A-Z]+/g, n => P[n] ?? n)); console.log(P);
