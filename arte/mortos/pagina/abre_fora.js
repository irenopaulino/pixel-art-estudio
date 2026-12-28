// Descomprime o motor fora da pagina: quando termina, toda a memoria usada na conta e devolvida ao aparelho.
import abre, { decompress } from './abre.js';
onmessage = async e => { try { await abre({ module_or_path: e.data.abre }); const m = decompress(new Uint8Array(e.data.motor)); postMessage(m.buffer, [m.buffer]); } catch (x) { postMessage(String(x)); } };
