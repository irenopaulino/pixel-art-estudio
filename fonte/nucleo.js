/* Nucleo da oficina: le o texto da IA, monta os desenhos e faz o laudo. Mesmo resultado que scripts/oficina.py. */
const PADRAO = `K 1f1430 contorno
A c4705c pele sombra
B f0a878 pele meio
C ffd8a8 pele luz
D 4a2838 cabelo sombra
E 7c4238 cabelo meio
F b87048 cabelo luz
G 28508c roupa sombra
H 3c84c4 roupa meio
J 74c4ec roupa luz
L 3c3460 calca sombra
M 5c5488 calca meio
N 8c84b4 calca luz
P 5c6880 metal sombra
Q 98a8bc metal meio
R e4f0f4 metal luz
S 5c3428 couro sombra
T 945834 couro meio
U d09850 couro luz
X 1f1430 olho
W ffffff brilho`;
const TONS = ["contorno","sombra","meio","luz","brilho","olho"];
const V4 = [[0,-1],[-1,0],[1,0],[0,1]], V8 = [[-1,-1],[0,-1],[1,-1],[-1,0],[1,0],[-1,1],[0,1],[1,1]];
const NOMES = {vermelho:"c83c3c",azul:"3c78c8",verde:"4ca854",amarelo:"e4b83c",laranja:"dc7c34",roxo:"7c4cb4",rosa:"dc74a4",marrom:"8c5434",preto:"3c3c50",cinza:"8890a4",branco:"c4ccd8",dourado:"d8a038",ciano:"44b4d0",vinho:"8c2c48",bege:"c8a47c",prata:"98a8bc"};
const CAB = ["TAMANHO","ESPELHO","LUZ","CONTORNO","FUNDO","CINTURA","CORPO","DESCE","ENCAIXE"];
const limpo = t => t.normalize("NFD").replace(/[\u0300-\u036f]/g,"");
const d2 = n => String(n).padStart(2,"0"), div = (a,b) => Math.floor(a/b), int = t => parseInt(t,10);
const conta = (t,c) => { let n = 0; for (const k of t) if (k===c) n++; return n; };
const vira = t => [...t].reverse().join("");
const pt = n => ".".repeat(Math.max(0,n));
function cor(l){
  const m = l.match(/^([A-Za-z])\s*[:=\-]?\s*#?([0-9a-fA-F]{6})(?![0-9A-Za-z_])\s*(.*)$/); if (!m) return null;
  let n = limpo(m[3]).toLowerCase().replace(/[^a-z0-9 ]/g," ").split(" ").filter(Boolean); if (!n.length) n = ["cor"];
  const f = n[n.length-1], tom = TONS.includes(f) ? f : "meio";
  return [m[1],{hex:m[2].toLowerCase(),mat:(TONS.includes(f)?n.slice(0,-1):n).join(" ")||tom,tom}];
}
const coresPadrao = () => Object.fromEntries(PADRAO.split("\n").map(cor));
function fileira(t){
  t = t.replace(/=\s*\d+\s*$/,"").replace(/[,+]/g," ").trim().replace(/(\d)\s*[x*]\s*(?=[A-Z.])/g,"$1");
  if (/^(\d+\s*[A-Za-z.]\s*)+$/.test(t)) return [...t.matchAll(/(\d+)\s*([A-Za-z.])/g)].map(m=>m[2].repeat(Math.min(int(m[1]),200))).join("");
  if (/^[A-Za-z. ]+$/.test(t)) return t.replace(/ /g,"");
  return null;
}
function faixa(t){
  const r = new Set();
  for (const m of t.matchAll(/(\d+)(?:\s*(?:-|a)\s*(\d+))?/g)){ const a = int(m[1]), b = int(m[2]||m[1]); for (let i=Math.min(a,b);i<=Math.max(a,b)&&i<999;i++) r.add(i); }
  return [...r].sort((a,b)=>a-b);
}
const copia = (s,nome) => ({...s,nome,L:[...s.L],cores:{...s.cores},pontos:{...s.pontos},erros:[],nova:true});
const rgb = h => [0,2,4].map(i=>parseInt(h.slice(i,i+2),16));
function rampa(h,tom,t=58){ const k = 100-t;
  let [r,g,b] = rgb(h);
  if (tom==="sombra") [r,g,b] = [div(r*t,100),div(g*(t-4),100),Math.min(255,div(b*(t+6),100)+14)];
  else if (tom==="luz") [r,g,b] = [r+div((255-r)*div(k*46,42),100),g+div((255-g)*k,100),b+div((255-b)*div(k*28,42),100)];
  return [r,g,b].map(v=>v.toString(16).padStart(2,"0")).join("");
}
const PONTOS = ["topo","olho","queixo","ombro_frente","ombro_tras","cotovelo_frente","cotovelo_tras","mao_frente","mao_tras","cintura","quadril","joelho_frente","joelho_tras","pe_frente","pe_tras","nariz","pescoco","costas","barriga","ancas","rabo","pata_frente","pata_tras"];
const PONTO = new RegExp("\\b("+PONTOS.join("|")+")\\b(?:\\s?([+-]\\d+))?(?:\\s?,\\s?([+-]?\\d+))?","gi");
const trocaPontos = l => l.replace(PONTO,(_,k,a,b)=>`${10000*(PONTOS.indexOf(k.toLowerCase())+1)+Math.max(-400,Math.min(400,int(a||"0")))},${int(b||"0")}`);
const mapaP = (P,x,y) => Object.fromEntries(Object.entries(P).map(([k,[a,b]])=>[k,[a+x,b+y]])), temP = p => p&&Object.keys(p.pontos).length>0;
function achaPontos(s,pts,dx,dy){ const r = [];
  for (let [x,y] of pts){ if (x>5000){ const q = s.pontos[PONTOS[Math.min(PONTOS.length,div(x+5000,10000))-1]]; if (!q) return null; x = q[0]-dx+(x+5000)%10000-5000; y = q[1]-dy+y; } r.push([x,y]); }
  return r; }
function move(s,linhas,lado,n){
  const L = s.L, w = s.w; linhas = linhas.filter(y=>y>=0&&y<L.length); if (!linhas.length) return;
  if (lado==="direita"||lado==="esquerda"){ for (const y of linhas) L[y] = lado==="direita" ? (pt(n)+L[y]).slice(0,w) : (L[y]+pt(n)).slice(n,n+w); return; }
  let a = linhas[0], b = linhas[linhas.length-1];
  for (let k=0;k<n;k++){ const P = L.slice(a,b+1);
    if (lado==="baixo"){
      if (b+1<L.length) L[b+1] = [...P[P.length-1]].map((p,i)=>p!=="."?p:L[b+1][i]).join("");
      L.splice(a,b+1-a,pt(w),...P.slice(0,-1)); a++; b = Math.min(b+1,L.length-1);
    } else { if (a===0){ L.unshift(pt(w)); s.oy++; a = 1; b++; } L.splice(a-1,b-a+1,...P); a--; b--; } }
}
function junta(s,p,col,lin,atras){
  const pw = p.w, w = s.w, lado = Math.max(0,1-col,col+pw-1-w), topo = Math.max(0,1-lin);
  const L = [...Array(topo).fill(pt(w+2*lado)),...s.L.map(l=>pt(lado)+l+pt(lado))];
  s.w = w+2*lado; s.ox += lado; s.oy += topo; s.pontos = mapaP(s.pontos,lado,topo);
  if (temP(p)){ s.pontos = mapaP(p.pontos,col-1+lado,lin-1+topo); const casa = coresPadrao(), dele = {}; for (const q of Object.values(p.cores)) dele[q.mat+" "+q.tom] = q.hex;
    for (const c in s.cores){ const q = s.cores[c], z = casa[c], h = dele[q.mat+" "+q.tom]; if (h && z && z.hex===q.hex && z.mat===q.mat && z.tom===q.tom) s.cores[c] = {...q,hex:h}; } }
  const troca = {};
  for (const c of [...new Set(p.L.join(""))].filter(c=>c!==".").sort()){ if (!p.cores[c]) continue;
    let n = c;
    if (s.cores[c] && s.cores[c].mat!==p.cores[c].mat) n = [..."IOVYZabcdefghijklmnopqrstuvwxyz"].find(k=>!s.cores[k]&&!p.cores[k])||c;
    troca[c] = n; if (!s.cores[n]) s.cores[n] = p.cores[c]; }
  p.L.forEach((l,j)=>{ const y = lin-1+topo+j; if (y>=L.length) return; const t = [...L[y]];
    [...l].forEach((c,i)=>{ const x = col-1+lado+i; if (troca[c] && (!atras||t[x]===".")) t[x] = troca[c]; }); L[y] = t.join(""); });
  s.L = L;
}
/* + sobe um tom, - desce um tom. Feitas a mao, com falhas, para nao virar papel de parede */
const TEXTURAS = {
tijolo:`........--......
................
...---......--..
................
..........-.....
.--.............
................
......---.......
.............--.
................
.--.....--......
................
....-.........--
................`.split("\n"),
telha:`..--......--
............
......--....
............
--......--..
............
....--......
............`.split("\n"),
rocha:`...-........--..
....--.....-....
......-...-.....
........--......
.+..............
..++.....-......
....-.....-.....
.....-.....--...
-.....-......--.
.--.............
...-....++......
..........-.....
.....-.....-....
....-...........`.split("\n"),
madeira:`..-....-..
..-....-..
..-.......
.......-..
..-....-..
.....+....
..-....-..
..-....-..
.......-..
..-....-..
..-.......`.split("\n"),
};
const DE_CASA = {ar1:"2c3454",ar2:"46547c",ar3:"6c82a8",ar4:"9cb4cc",aceso:"f8d070",frente:"14121f"};
const matK = (C,mat) => { const k = {}; for (const c of Object.keys(C).sort().reverse()) if (C[c].mat===mat) k[C[c].tom] = c; return k; };
const mats = C => [...new Set(Object.values(C).map(q=>q.mat))].sort().join(", ")+".";
function sapato(s){
  const Z = s.pontos||{}, C = s.cores, k = matK(C,"calca"), G = [];
  for (const a of ["frente","tras"]){ const j = Z["joelho_"+a], q = Z["pe_"+a]; if (j&&q&&(j[0]!==q[0]||j[1]!==q[1])) G.push([j[0]-s.ox,j[1]-s.oy,q[0]-j[0],q[1]-j[1],(q[0]-j[0])**2+(q[1]-j[1])**2]); }
  if (!G.length||!k.meio) return;
  s.L = s.L.map((t,y)=>[...t].map((c,x)=>{ if (!C[c]||C[c].mat!=="bota") return c;
    const e = G.map(([a,b,m,n,d])=>[((x+1-a)*n-(y+1-b)*m)**2/d,((x+1-a)*m+(y+1-b)*n)/d]).reduce((p,q)=>q[0]<p[0]?q:p);
    return e[1]<.8?k[C[c].tom]||k.meio:c; }).join(""));
}
function textura(s,mat,tipo){
  if (tipo==="sapato"){ sapato(s); return ""; }
  const T = TEXTURAS[tipo], k = matK(s.cores,mat); if (!T) return `TEXTURA: nao existe "${tipo}". Use `+Object.keys(TEXTURAS).join(", ")+".";
  if (!k.sombra||!k.meio||!k.luz) return `TEXTURA: pinte "${mat}" antes, com FORMA ou CAIXA.`;
  const sobe = {[k.sombra]:k.sombra,[k.meio]:k.luz,[k.luz]:k.luz}, desce = {[k.sombra]:k.sombra,[k.meio]:k.sombra,[k.luz]:k.meio};
  s.L = s.L.map((t,y)=>{ const m = T[y%T.length]; return [...t].map((c,x)=>{ const q = m[x%m.length]; return q==="+"?sobe[c]||c:q==="-"?desce[c]||c:c; }).join(""); }); return "";
}
function risca(a,b){
  let [x,y] = a; const [X,Y] = b, r = [], dx = Math.abs(X-x), dy = -Math.abs(Y-y); let e = dx+dy;
  while (r.length<600){ r.push([x,y]); if (x===X&&y===Y) break; const d = 2*e; if (d>=dy){ e += dy; x += x<X?1:-1; } if (d<=dx){ e += dx; y += y<Y?1:-1; } }
  return r;
}
function pintaForma(s,tipo,nome,pts,chata,dx,dy){
  const C = s.cores, w = s.w, h = s.L.length, Q = new Map(), poe = (x,y) => Q.set(x+","+y,[x,y]), teto = v=>Math.max(-200,v), chao = v=>Math.min(400,v);
  if (tipo==="bola" && pts.length>1){ const [[cx,cy],[p,q]] = pts, rx = Math.abs(p), ry = Math.abs(q), A = (2*rx+1)**2, B = (2*ry+1)**2;
    for (let y=cy-ry;y<=cy+ry;y++) for (let x=cx-rx;x<=cx+rx;x++) if (4*(x-cx)**2*B+4*(y-cy)**2*A<=A*B) poe(x,y); }
  else if (tipo==="caixa" && pts.length>1){ const [[a,b],[c,d]] = pts; for (let y=teto(Math.min(b,d));y<=chao(Math.max(b,d));y++) for (let x=teto(Math.min(a,c));x<=chao(Math.max(a,c));x++) poe(x,y); }
  else if (pts.length>1||tipo==="risco"){ const J = pts.length>1?pts.slice(1).map((b,i)=>[pts[i],b]):[[pts[0],pts[0]]]; for (const [a,b] of J) risca(a,b).forEach(p=>poe(...p));
    if (tipo==="forma"){ const Z = pts.map((a,i)=>[a,pts[(i+1)%pts.length]]), Ys = pts.map(p=>p[1]); for (const [a,b] of Z) risca(a,b).forEach(p=>poe(...p));
      for (let y=teto(Math.min(...Ys));y<=chao(Math.max(...Ys));y++){ const X = []; for (let [[xa,ya],[xb,yb]] of Z){ if (ya>yb) [xa,ya,xb,yb] = [xb,yb,xa,ya]; if (ya<=y&&y<yb) X.push(xa+div(2*(y-ya)*(xb-xa)+yb-ya,2*(yb-ya))); }
        X.sort((a,b)=>a-b); for (let i=0;i+1<X.length;i+=2) for (let x=X[i];x<=X[i+1];x++) poe(x,y); } } }
  else return `${tipo.toUpperCase()}: faltam pontos. Exemplo: ${tipo.toUpperCase()} pedra 10,20 30,40`;
  let so = "", letra;
  if (C[nome]){ chata = true; letra = () => nome; }
  else { let mat = nome.toLowerCase(); const m = mat.match(/^(.*) (sombra|meio|luz)$/); if (m){ mat = m[1]; so = m[2]; }
    const k = matK(C,mat), tem = Object.keys(k).sort(); if (!tem.length && !DE_CASA[mat]) return `${tipo.toUpperCase()}: nao existe a cor "${nome}". Crie antes em CORES. Existem: `+mats(C);
    const base = tem.length?C[k.meio||k[tem[0]]].hex:DE_CASA[mat];
    letra = t => { if (!k[t]){ const n = [..."IOVYZabcdefghijklmnopqrstuvwxyz"].find(c=>!C[c])||"Z"; C[n] = {hex:rampa(base,t),mat,tom:t}; k[t] = n; } return k[t]; };
    if (so||tipo==="risco"||DE_CASA[mat]) chata = true; }
  const linhas = {}; for (const [x,y] of Q.values()) (linhas[y]=linhas[y]||[]).push(x);
  for (const y of Object.keys(linhas).map(Number).sort((a,b)=>a-b)){ const j = y-1+dy; if (j<0||j>=h) continue; const X = linhas[y].sort((a,b)=>a-b), t = [...s.L[j]], n = X.length;
    X.forEach((x,i)=>{ const q = s.luz!=="esquerda"?i:n-1-i, tom = so||(chata||n<3?"meio":q*100<38*n?"sombra":q>=n-Math.max(1,div(n*18,100))?"luz":"meio"); if (x-1+dx>=0&&x-1+dx<w) t[x-1+dx] = letra(tom); });
    s.L[j] = t.join(""); }
  return "";
}
function pronta(tipo,s,c,nome,S){
  c = Math.max(2,Math.min(c,s.L.length-2));
  const q = suf => S[nome+"_"+suf] = {...copia(s,nome+"_"+suf),pronta:true,nova:s.nova};
  const n = q("1").nome;
  if (tipo==="flutuar") return [0,1,2,3,2,1].map(d=>[n,160,0,d]);
  const m = q("2"), cima = [...Array(c).keys()];
  if (tipo==="respirar"){ move(m,cima,"baixo",1); return [[n,420,0,0],[m.nome,420,0,0]]; }
  const e = q("3");
  if (tipo==="pular"){
    m.L = [pt(s.w),pt(s.w),...m.L.slice(0,c),...m.L.slice(c+2)]; e.L = [...e.L.slice(0,c),e.L[c-1],e.L[c-1],...e.L.slice(c)];
    const a = m.nome, z = e.nome;
    return [[n,260,0,0],[a,120,0,0],[z,60,0,6],[z,60,0,14],[n,70,0,20],[n,90,0,23],[n,70,0,21],[n,60,0,15],[z,60,0,6],[a,110,0,0],[n,260,0,0]];
  }
  m.L = m.L.map(l=>l.replace(/[^.]/g,"W")); m.cores.W = {hex:"ffffff",mat:"brilho",tom:"brilho"}; if (!s.ox) move(e,cima,"esquerda",1);
  return [[n,260,0,0],[m.nome,70,0,0],[e.nome,70,-3,2],[e.nome,80,-5,3],[e.nome,70,-6,1],[n,300,-6,0]];
}
const menor = (L,f) => { let r = L[0], m = f(r); for (const x of L){ const v = f(x); if (v<m){ m = v; r = x; } } return r; };
const maior = (L,f) => menor(L,x=>-f(x));
function naPaleta(s,pal){
  const usou = {}, K = Object.keys(s.cores).sort((a,b)=>TONS.indexOf(s.cores[a].tom)-TONS.indexOf(s.cores[b].tom)||(a<b?-1:1));
  for (const c of K){ const k = s.cores[c]; if (k.tom==="brilho") continue;
    const u = usou[k.mat] = usou[k.mat]||[], x = rgb(k.hex), L = pal.filter(h=>!u.includes(h)); if (!L.length) continue;
    const linha = ["contorno","olho"].includes(k.tom), h = menor(L,linha?brilho:h=>dist(rgb(h),x));
    if (linha || dist(rgb(h),x)<(familiaCor(rgb(h))===familiaCor(x)?26000:6000)){ s.cores[c] = {...k,hex:h}; u.push(h); } }
}
function pixels(s){
  if (s.clima) return acende(s);
  const C = s.cores, L = s.L, w = s.w, h = L.length, R = L.map(t=>[...t].map(c=>C[c]?C[c].hex:""));
  if (s.linha!=="colorido") return R;
  const em = (x,y) => x>=0&&x<w&&y>=0&&y<h ? C[L[y][x]] : undefined, memo = {};
  for (let y=0;y<h;y++) for (let x=0;x<w;x++){ const k = em(x,y); if (!k||k.tom!=="contorno"||V4.every(([a,b])=>em(x+a,y+b))) continue;
    const v = [...V4,...V8].map(([a,b])=>em(x+a,y+b)).find(q=>q&&["sombra","meio","luz"].includes(q.tom)); if (!v) continue;
    if (!memo[v.mat]){ const e = rampa(Object.values(C).filter(q=>q.mat===v.mat).map(q=>q.hex).sort((a,b)=>brilho(a)-brilho(b)||(a<b?-1:1))[0],"sombra"), P = s.pal.filter(q=>brilho(q)<75);
      memo[v.mat] = P.length ? menor(P,q=>dist(rgb(q),rgb(e))) : e; }
    R[y][x] = memo[v.mat]; }
  return R;
}
const GRUDADO = /(?<![\w,])(?:(?:SPRITE|TAMANHO|ESPELHO|CORES|DESENHO|JUNTA|VESTE|TINTA|FORMA|CAIXA|BOLA|RISCO|TEXTURA|MOVE|PERSONAGEM|BASE|MUDA|COPIA|PRONTA|ANIMA|ANIMACAO|ENCAIXE|CLIMA|PALETA|ESTILO|FUNDO|ROUPA|COR|FIM)(?=[\s:]|$)|LUZ(?=\s*:?\s*(?:direita|esquerda|cima))|CONTORNO(?=\s*:?\s*(?:sim|n[aã]o)))/g;
function desgruda(texto){
  return texto.split("\n").map(l=>{ const n = l.match(GRUDADO)||[]; if (!(n.length>2||n.length===2&&n.includes("FIM"))) return l;
    return l.replace(GRUDADO,"\n$&").replace(/\s(?=\d{1,3}\s?[:|]\s*\d+[A-Za-z.](?:\s|$))/g,"\n").replace(/\s(?=[A-Za-z]\s[0-9A-Fa-f]{6}\s)/g,"\n")
      .replace(/(ANIMA(?:CAO)?\s*:?\s*\w+)\s+([^\n]*)/g,(_,a,b)=>a+"\n"+b.replace(/(\s\d+(?:\s(?:SOBE|DESCE|FRENTE|TRAS)\s\d+)*)\s+(?=\w)/gi,"$1\n")); }).join("\n");
}
const CORPO = /^\W*JUNTA\s*:?\s*(homem|magro|forte|mulher|cao|lobo|felino)_(parado|andar1|andar2|guarda|arco|sentado|andando|correndo)\b/i;
const ANTIGA = /^\W*VESTE\b.*\b(capa|capuz|tunica|casaco|aljava|chapeu|arco|espada|cajado|sapato)\b/i;
function expande(texto){
  const r = [], L = texto.split("\n"), novo = /^\W*(SPRITE|PERSONAGEM|MUDA|COPIA|PRONTA|ANIMA|ANIMACAO|PALETA|ESTILO|CLIMA|ROUPA|FIM)\b/i; let i = 0;
  while (i<L.length){ const m = L[i].match(/^\W*SPRITE\s*:?\s*(\w+)(.*)$/i); if (!m){ r.push(L[i++]); continue; }
    let j = i+1; while (j<L.length && !novo.test(L[j])) j++;
    const B = L.slice(i+1,j), n = m[1], a = B.map(l=>l.match(CORPO)).find(Boolean); i = j<L.length&&/^\W*FIM\b/i.test(L[j])?j+1:j;
    if (a && ["homem","magro","forte","mulher"].includes(a[1].toLowerCase()) && !B.some(l=>ANTIGA.test(l))) B.splice(B.findIndex(l=>CORPO.test(l))+1,0,"VESTE sapato");
    r.push(`SPRITE ${n}${m[2]}`,...B.map(l=>CORPO.test(l)?l.replace(/_(anda|corre)ndo\b/gi,"_$11"):l),"FIM"); if (!a) continue;
    const solto = B.some(l=>/^\W*\d+\s*[:|]/.test(l)||/^\W*(FORMA|CAIXA|BOLA|RISCO)\b/i.test(l)&&(l.replace(PONTO," ").match(/-?\d+\s*,\s*-?\d+/g)||[]).length>(/^\W*BOLA/i.test(l)?1:0));
    const pose = a[2].toLowerCase(), bicho = ["cao","lobo","felino"].includes(a[1].toLowerCase()), mexe = pose==="andando"||pose==="correndo";
    const faz = solto&&mexe?[pose]:solto||pose==="arco"||pose==="sentado"?[]:bicho?["andando","correndo"]:["andando"];
    const quadro = (nome,p) => [`SPRITE ${nome}${m[2]}`,`FAMILIA ${n}`,...B.map(l=>CORPO.test(l)?l.replace(new RegExp("_"+pose+"\\b","gi"),"_"+p):l),"FIM"];
    if (!solto){ if (mexe) r.push(...quadro(n+"_base","parado"),`PRONTA respirar ${n}_base COMO ${n}_parado`); else r.push(`PRONTA respirar ${n} COMO ${n}_parado`); }
    for (const t of faz){ for (let k=1;k<7;k++) r.push(...quadro(`${n}_${t}${k}`,(t==="correndo"?"corre":pose==="guarda"?"mira":"anda")+k)); r.push(`ANIMA ${n}_${t}`); for (let k=1;k<7;k++) r.push(`${n}_${t}${k} ${t==="andando"?120:75}`); r.push("FIM"); } }
  return r.join("\n");
}
function le(texto,antes){
  antes = antes||{S:{},A:{},P:{}};
  const S = {}, A = {}, P = {}, E = [];
  for (const [n,s] of Object.entries(antes.S)) if (!s.pronta) S[n] = {...s,nova:false};
  for (const [n,a] of Object.entries(antes.A)) if (!antes.P[n]) A[n] = {...a,nova:false};
  for (const [n,p] of Object.entries(antes.P)) P[n] = {...p,nova:false};
  let s = null, modo = "", an = null, alvo = null, ops = [], quem = "", m, pal = [], linha = "", tons = 58, clima = null, veste = "", marca = 0;
  const U = {}; for (const [n,v] of Object.entries(antes.U||{})) U[n] = [...v];
  const familia = n => [n,...Object.keys(S).filter(k=>S[k].fam===S[n].fam&&k!==n&&S[n].fam===n)];
  const soma = (y,t,certo) => { const d = t.length-certo; return `Linha ${d2(y)} soma ${t.length}, precisa somar ${certo}. `+(d>0?`Sobrou ${d}.`:`Faltou ${-d}.`); };
  function monta(){
    const w = s.w, meia = div(w+1,2), certo = s.espelho?meia:w;
    for (let y=1;y<=s.h;y++){ let t = s.lin[y];
      if (t===undefined && ops.some(o=>o[0]==="forma"||o[0]==="junta"&&!Object.keys(s.lin).length)) t = pt(certo);
      if (t===undefined){ s.erros.push(`Falta a linha ${d2(y)}.`); t = ""; }
      else if (t.length!==certo && !(s.espelho&&t.length===w)) s.erros.push(soma(y,t,certo));
      if (s.espelho && t.length!==w){ t = (t+pt(meia)).slice(0,meia); t += vira(t).slice(w%2); }
      s.L.push((t+pt(w)).slice(0,w)); }
    for (const y of Object.keys(s.lin).map(Number).sort((a,b)=>a-b)) if (y>s.h) s.erros.push(`Linha ${d2(y)} passa da altura ${s.h}.`);
    S[s.nome] = s;
  }
  function fecha(){
    if (s){ if (s.w<1||s.h<1) E.push(`SPRITE ${s.nome}: falta a linha TAMANHO, por exemplo TAMANHO 20x24.`); else { monta(); alvo = s.nome; } }
    if (alvo) aplica(alvo,ops);
    s = null; alvo = null; ops = [];
  }
  function aplica(nome,ops){
    const F = familia(nome), dono = S[nome], base = dono.oy; for (const n of F) Object.assign(S[n],{pal,linha,clima});
    for (const v of F.map(n=>S[n])){ const vr = v!==dono;
      for (const o of ops){
        if (o[0]==="linha"){ const y = o[1]; let t = o[2]; if (vr && y-base>v.corpo) continue;
          const i = y-1-base+v.oy+(vr?v.desce:0), w = v.w;
          if (v.espelho && t.length===div(w+1,2) && w>1) t += vira(t).slice(w%2);
          if (y<1||y>dono.L.length){ if (!vr) v.erros.push(`Linha ${d2(y)} passa da altura ${v.L.length}.`); }
          else if (t.length!==w){ if (!vr) v.erros.push(soma(y,t,w)+" Deixei a linha antiga."); }
          else if (i<v.L.length) v.L[i] = t; }
        else if (o[0]==="move") move(v,o[1].filter(y=>!vr||y-base<=v.corpo).map(y=>y-1-base+v.oy+(vr?v.desce:0)),o[2],o[3]);
        else if (o[0]==="cab") v[o[1]] = o[2];
        else if (o[0]==="erro" && !vr) v.erros.push(o[1]);
      }
      for (const o of ops) if (o[0]==="junta" && !temP(v) && temP(S[o[1]])){ const e = S[o[1]].encaixe||[1,1], [x,y] = o[2] ? [o[2]+v.ox-v.ox0,o[3]+v.oy-base] : [e[0]+v.ox,e[1]+v.oy]; v.pontos = mapaP(S[o[1]].pontos,x-1,y+v.desce-1); }
      for (const o of ops) if (o[0]==="tinta"){ if (!Object.values(v.cores).some(q=>q.mat===o[1])) v.cores[[..."IOVYZabcdefghijklmnopqrstuvwxyz"].find(c=>!v.cores[c])||"Z"] = {hex:o[2],mat:o[1],tom:"meio"}; }
        else if (o[0]==="forma"){ const dx = v.ox-v.ox0, dy = v.oy-base+v.desce, pts = achaPontos(v,o[3],dx,dy);
          const e = pts?pintaForma(v,o[1],o[2],pts,o[4],dx,dy):`${o[1].toUpperCase()} ${o[2]}: ombro, mao e cintura so existem com um corpo. Escreva antes JUNTA homem_parado, por exemplo.`; if (e&&!vr) v.erros.push(e); }
        else if (o[0]==="textura"){ const e = textura(v,o[1],o[2]); if (e&&!vr) v.erros.push(e); }
        else if (o[0]==="junta"){ const corpo = ops.find(q=>q[0]==="junta"&&temP(S[q[1]])), p = S[o[1]]||S[(corpo?corpo[1].split("_")[0]:"")+"_"+o[1]];
        if (!p){ if (!vr) v.erros.push(`JUNTA: nao existe peca chamada "${o[1]}". Pecas: `+Object.keys(S).filter(k=>S[k].encaixe).join(", ")+"."); continue; }
        if (o[5]){ const q = achaPontos(v,[o[5]],0,0); if (!q){ if (!vr) v.erros.push(`JUNTA ${o[1]}: esse ponto so existe com um corpo. Escreva antes JUNTA cao_parado, por exemplo.`); continue; }
          const a = p.ancora||[1,1]; junta(v,p,q[0][0]-a[0]+1,q[0][1]-a[1]+1,o[4]); continue; }
        const e = p.encaixe||[1,1,false], [x,y] = o[2] ? [o[2]+v.ox-v.ox0,o[3]+v.oy-base] : [e[0]+v.ox,e[1]+v.oy];
        junta(v,p,x,y+v.desce,o[4]||e[2]); }
      for (const o of ops){
        if (o[0]==="cor") v.cores[o[1]] = o[2];
        else if (o[0]==="mat"){ let ok = false;
          for (const c in v.cores) if (v.cores[c].mat===o[1]){ v.cores[c] = {...v.cores[c],hex:rampa(o[2],v.cores[c].tom,tons)}; ok = true; }
          if (!ok && !vr) v.erros.push(`COR: nao existe "${o[1]}" neste desenho. Existem: `+[...new Set(Object.values(v.cores).map(k=>k.mat))].sort().join(", ")+"."); }
      }
      v.ox0 = v.ox; }
  }
  const fila = expande(desgruda(texto.replace(/\r/g,""))).split("\n").reverse();
  while (fila.length){ const bruta = fila.pop();
    if (bruta==="\x02"){ marca = ops.length; continue; }
    if (bruta==="\x01"){ let i = ops.slice(0,marca).findIndex(o=>o[0]==="junta"&&temP(S[o[1]])); if (i<0) i = marca; ops = [...ops.slice(0,i),...ops.slice(marca),...ops.slice(i,marca)]; continue; }
    let l = bruta.trim();
    if (!/^[A-Za-z]\s*[:=\-]?\s*#/.test(l)) l = l.replace(/[`*#>]+/g," ").trim();
    l = l.replace(/^[-\u2022]\s+/,""); if (!l) continue;
    if (/^(FORMA|CAIXA|BOLA|RISCO|JUNTA)\b/i.test(l)) l = trocaPontos(l);
    let up = limpo(l).toUpperCase();
    if (veste){ if (up==="FIM") veste = ""; else U[veste].push(l); continue; }
    if (m = up.match(/^ROUPA\s*:?\s*(\w+)\s*(ATRAS)?$/)){ fecha(); modo = ""; veste = m[1].toLowerCase(); U[veste] = [m[2]||""]; continue; }
    if (m = limpo(bruta).toUpperCase().replace(/#/g," ").trim().match(/^PALETA\s*:?\s+(.*)$/)){ fecha(); modo = ""; pal = (m[1].match(/\b[0-9A-F]{6}\b/g)||[]).map(x=>x.toLowerCase()); continue; }
    if (/^ESTILO\s*:?\s+(CONTORNO|TONS)/.test(up)){ fecha(); modo = ""; linha = up.includes("COLORID")?"colorido":""; m = up.match(/TONS\s+(\d+)/); tons = m?Math.max(40,Math.min(int(m[1]),85)):58; continue; }
    if (/^CLIMA\s+\w/.test(up)){ fecha(); modo = ""; clima = deClima(up); continue; }
    if (m = up.match(/^SPRITE\s*:?\s*(\w+)/)){ fecha(); const n = m[1].toLowerCase();
      s = {nome:n,fam:n,w:0,h:0,espelho:false,luz:"direita",contorno:true,fundo:"191d30",cores:coresPadrao(),pontos:{},lin:{},L:[],erros:[],nova:true,pronta:false,cintura:0,corpo:0,desce:0,encaixe:null,ox:0,oy:0,ox0:0};
      modo = "cab"; an = null; if (m = up.match(/(\d+)\s*X\s*(\d+)/)){ s.w = Math.min(int(m[1]),128); s.h = Math.min(int(m[2]),128); } continue; }
    if (m = up.match(/^COPIA\s*:?\s*(\w+)\s*(?:COMO|->|=>|PARA)\s*(\w+)/)){ fecha(); const b = m[1].toLowerCase(), n = m[2].toLowerCase(); an = null; modo = "cab";
      if (!S[b]){ E.push(`COPIA: nao existe sprite chamado "${b}". Cole antes o bloco dele.`); continue; }
      const f = S[b].fam, de = S[b]; S[n] = {...copia(de,n),fam:n.startsWith(f+"_")?f:n,encaixe:n!==b?null:de.encaixe,ox0:de.ox}; alvo = n; continue; }
    if (m = up.match(/^PERSONAGEM\s*:?\s*(\w+)(?:\s*,?\s*BASE\s*:?\s*(\w+))?/)){ fecha(); modo = "pers"; an = null; quem = m[1].toLowerCase(); if (!m[2]) continue; up = "BASE "+m[2]; }
    if (modo==="pers" && (m = up.match(/^BASE\s*:?\s*(\w+)/))){ const b = m[1].toLowerCase(); let n = quem; modo = "cab";
      if (!S[b]){ E.push(`PERSONAGEM ${n}: nao existe base "${b}". Bases: `+Object.keys(S).filter(k=>S[k].corpo&&S[k].fam===k&&!S[k].nova).join(", ")+"."); continue; }
      if (n===b) n += "_novo";
      const de = {}; for (const k of familia(b)) de[k] = n+k.slice(b.length);
      for (const k in de) S[de[k]] = {...copia(S[k],de[k]),fam:n,ox0:S[k].ox};
      for (const k of Object.keys(A).filter(k=>A[k].fam===b)) A[n+k.slice(b.length)] = {fam:n,nova:true,q:A[k].q.map(q=>[de[q[0]]||q[0],...q.slice(1)])};
      for (const k of Object.keys(P).filter(k=>P[k].base===b)) P[n+k.slice(b.length)] = {...P[k],base:n,nova:true};
      alvo = n; continue; }
    if (m = up.match(/^MUDA\s*:?\s*(\w+)/)){ fecha(); const n = m[1].toLowerCase(); an = null; modo = "cab";
      if (!S[n]){ E.push(`MUDA: nao existe desenho chamado "${n}". Existem: `+(Object.keys(S).filter(k=>S[k].nova).join(", ")||"nenhum")+"."); continue; }
      for (const k of familia(n)) Object.assign(S[k],{nova:true,erros:[],ox0:S[k].ox});
      for (const v of [...Object.values(A),...Object.values(P)]) v.nova = v.nova||(v.fam!==undefined?v.fam:v.base)===n;
      alvo = n; continue; }
    if (m = up.match(/^PRONTA\s*:?\s*(\w+)\s+(\w+)(?:\s+CINTURA\s+(\d+))?\s*(?:COMO|->)\s*(\w+)/)){ fecha(); const t = m[1].toLowerCase(), b = m[2].toLowerCase(), n = m[4].toLowerCase(); an = null; modo = "";
      if (!S[b]) E.push(`PRONTA: nao existe sprite chamado "${b}".`);
      else if (!["respirar","flutuar","pular","dano"].includes(t)) E.push(`PRONTA: movimento "${t}" nao existe. Use respirar, flutuar, pular ou dano.`);
      else { delete A[n]; P[n] = {tipo:t,base:b,c:int(m[3]||"0"),nova:true}; } continue; }
    if (m = up.match(/^ANIMA(?:CAO)?\s*:?\s*(\w+)/)){ fecha(); an = m[1].toLowerCase(); modo = "anima"; delete P[an];
      A[an] = {fam:(Object.values(S).find(v=>an.startsWith(v.fam+"_"))||{fam:""}).fam,nova:true,q:[]}; continue; }
    if (up==="FIM"){ fecha(); modo = ""; an = null; continue; }
    if (modo==="anima"){ if (m = up.match(/^(\w+)\s+(\d+)\b(.*)$/)){ let dx = 0, dy = 0;
        for (const k of m[3].matchAll(/(SOBE|DESCE|FRENTE|TRAS)\s+(\d+)/g)){ const n = int(k[2]); if (k[1]==="SOBE") dy += n; else if (k[1]==="DESCE") dy -= n; else if (k[1]==="FRENTE") dx += n; else dx -= n; }
        A[an].q.push([m[1].toLowerCase(),Math.max(20,int(m[2])),dx,dy]); } continue; }
    if (!s && !alvo) continue;
    if (m = up.match(/^FAMILIA\s+(\w+)$/)){ if (s){ s.fam = m[1].toLowerCase(); s.corpo = 999; } continue; }
    if (m = up.match(/^ANCORA\s+(-?\d+)\s+(-?\d+)$/)){ if (s) s.ancora = [int(m[1]),int(m[2])]; continue; }
    if (m = up.match(/^PONTOS\s+(.*)$/)){ if (s){ s.pontos = {}; for (const q of m[1].matchAll(/(\w+)\s+(\d+),(\d+)/g)) if (PONTOS.includes(q[1].toLowerCase())) s.pontos[q[1].toLowerCase()] = [int(q[2]),int(q[3])]; } continue; }
    if (m = up.match(/^VESTE\s*:?\s+(.*)$/)){ for (const n of (m[1].toLowerCase().match(/\w+/g)||[]).reverse())
        if (U[n]) fila.push(...(U[n][0]?["\x01"]:[]),...U[n].slice(1).reverse(),...(U[n][0]?["\x02"]:[]));
        else if (n!=="e"&&n!=="nada") ops.push(["erro",`VESTE: nao existe roupa chamada "${n}". Roupas: `+Object.keys(U).join(", ")+"."]); continue; }
    if (m = up.match(/^TINTA\s*:?\s+(\w+)\s*[:=]?\s+([0-9A-F]{6}|[A-Z]+)$/)){ let h = m[2].toLowerCase(); if (!/^[0-9a-f]{6}$/.test(h)) h = NOMES[h];
      ops.push(h?["tinta",m[1].toLowerCase(),h]:["erro",`TINTA: nao conheco a cor "${m[2].toLowerCase()}". Use 6 letras e numeros, por exemplo c83c3c.`]); continue; }
    if (m = up.match(new RegExp("^("+CAB.join("|")+")\\s*:?\\s+(\\S.*)$"))){ const v = m[2].toLowerCase(), k = m[1].toLowerCase(), n = (v.match(/-?\d+/g)||[]).map(int); let x;
      if (k==="tamanho"){ if (n.length>1 && s){ s.w = Math.min(Math.abs(n[0]),128); s.h = Math.min(Math.abs(n[1]),128); } continue; }
      if (k==="luz") x = ["direita","esquerda","cima"].find(d=>v.includes(d))||"direita";
      else if (k==="fundo"){ const f = v.match(/[0-9a-f]{6}/); x = f?f[0]:"191d30"; }
      else if (k==="encaixe") x = n.length>1?[n[0],n[1],v.includes("atras")]:null;
      else if (["cintura","corpo","desce"].includes(k)) x = n.length?n[0]:0;
      else x = v.startsWith("s");
      if (s) s[k] = x; else ops.push(["cab",k,x]); continue; }
    if (m = limpo(bruta).toUpperCase().replace(/#/g," ").trim().match(/^COR\s*:?\s+([A-Z ]+?)\s*[:=]?\s+#?([0-9A-F]{6}|[A-Z]+)\b/)){ let h = m[2].toLowerCase(); if (!/^[0-9a-f]{6}$/.test(h)) h = NOMES[h];
      ops.push(h?["mat",m[1].toLowerCase().trim(),h]:["erro",`COR: nao conheco a cor "${m[2].toLowerCase()}". Use 6 letras e numeros, por exemplo c83c3c.`]); continue; }
    if (m = up.match(/^TEXTURA\s*:?\s+([A-Z0-9 ]+?)\s+(?:COMO\s+|DE\s+)?([A-Z]+)$/)){ ops.push(["textura",m[1].toLowerCase(),m[2].toLowerCase()]); continue; }
    if (m = up.match(/^(FORMA|CAIXA|BOLA|RISCO)\s*:?\s+(.*?)\s*((?:-?\d+\s*[,X]\s*-?\d+[\s;]*)+)(.*)$/)){ const pts = [...m[3].matchAll(/(-?\d+)\s*[,X]\s*(-?\d+)/g)].map(q=>[int(q[1]),int(q[2])]), n = limpo(l).match(/^(?:FORMA|CAIXA|BOLA|RISCO)\s*:?\s+(\w+(?: [A-Za-z]+)*)/i);
      ops.push(["forma",m[1].toLowerCase(),n?n[1]:"",pts.slice(0,60),m[4].includes("CHAT")||m[4].includes("LIS")]); if (s) modo = "desenho"; continue; }
    if (m = up.match(/^JUNTA\s*:?\s*(\w+)(?:.*?COLUNA\s+(-?\d+).*?LINHA\s+(-?\d+))?(.*)$/)){ const n = m[1].toLowerCase(); if (n!=="nada"&&n!=="nenhuma") ops.push(["junta",n,int(m[2]||"0"),int(m[3]||"0"),up.includes("ATRAS"),(q=>q?[int(q[1]),int(q[2])]:null)(m[4].match(/(\d{5,}),(-?\d+)/))]); continue; }
    if (up.startsWith("CORES")){ modo = "cores"; if (s && up.includes("SO ESTAS")) s.cores = {}; continue; }
    if (up.startsWith("DESENHO")||up.startsWith("LINHAS:")){ modo = "desenho"; continue; }
    if (m = up.match(/^MOVE\s+(?:LINHAS?\s+)?([\d\s,A\-]+?)\s+(BAIXO|CIMA|DIREITA|ESQUERDA)(?:\s+(\d+))?$/)){ ops.push(["move",faixa(m[1].toLowerCase()),m[2].toLowerCase(),Math.min(int(m[3]||"1"),40)]); continue; }
    if (m = l.match(/^(?:LINHA\s+)?(\d+)\s*[:|)]\s*(.+)$/i)){ const y = int(m[1]), t = fileira(m[2]);
      if (t===null){ const e = `Linha ${d2(y)} ilegivel: "${m[2].slice(0,40)}". Escreva assim: ${d2(y)}: 3. 2K 5H`; if (s){ s.erros.push(e); if (s.lin[y]===undefined) s.lin[y] = ""; } else ops.push(["erro",e]); }
      else if (s) s.lin[y] = t; else ops.push(["linha",y,t]); continue; }
    if (modo!=="desenho"){ const c = cor(l); if (c && s) s.cores[c[0]] = c[1]; else if (c) ops.push(["cor",c[0],c[1]]); }
  }
  fecha();
  for (const v of Object.values(S)){ const ruins = {};
    v.L.forEach((t,y)=>{ for (const c of t) if (c!=="."&&!v.cores[c]) (ruins[c]=ruins[c]||[]).push(y+1); });
    for (const c in ruins) if (v.cores[c.toUpperCase()]) v.L = v.L.map(t=>t.split(c).join(c.toUpperCase()));
      else v.erros.push(`Letra ${c} nao tem cor. Aparece na linha ${d2(ruins[c][0])}. Crie a cor ou troque a letra.`); }
  for (const v of Object.values(S)) if (v.nova && v.pal && v.pal.length && !v.clima) naPaleta(v,v.pal);
  const T = {...S}, R = {};
  for (const n in P){ const p = P[n], b = S[p.base], z = b.pontos.cintura||b.pontos.barriga; R[n] = {fam:b.fam,nova:p.nova,q:pronta(p.tipo,b,p.c||(z?z[1]:(b.cintura||div(b.L.length*6,10))+b.oy),n,T)}; }
  for (const n in A){ for (const k of A[n].q) if (!T[k[0]]) E.push(`ANIMA ${n}: nao existe sprite chamado "${k[0]}".`); R[n] = {...A[n],q:A[n].q.filter(k=>T[k[0]])}; }
  return {S:T,A:R,P,U,E};
}
const brilho = h => { const [r,g,b] = rgb(h); return div(2126*r+7152*g+722*b,10000); };
const ordem = (a,b) => a[1]-b[1]||a[0]-b[0];
function grupos(P,V){
  const I = new Map(P.map(p=>[p[0]+p[1]*1000,p])), R = [];
  for (const p of [...P].sort(ordem)){ const k = p[0]+p[1]*1000; if (!I.has(k)) continue; I.delete(k); const f = [p], g = [];
    while (f.length){ const a = f.pop(); g.push(a); for (const [i,j] of V){ if (a[0]+i<0) continue; const q = a[0]+i+(a[1]+j)*1000; if (I.has(q)){ f.push(I.get(q)); I.delete(q); } } }
    R.push(g.sort(ordem)); }
  return R;
}
function lista(ys,n=10){
  ys = [...new Set(ys)].sort((a,b)=>a-b); const r = [];
  for (let i=0;i<ys.length;){ let j = i; while (j+1<ys.length && ys[j+1]===ys[j]+1) j++; r.push(i===j?d2(ys[i]):`${d2(ys[i])} a ${d2(ys[j])}`); i = j+1; }
  return r.slice(0,n).join(", ")+(r.length>n?" e outras":"");
}
function laudo(s){
  const w = s.w, h = s.L.length, C = s.cores, E = [...s.erros], W = []; let perde = 0;
  const em = (x,y) => { const c = x<0||y<0||x>=w||y>=h ? "." : s.L[y][x]; return c!=="."&&C[c] ? c : ""; };
  const g = []; for (let y=0;y<h;y++) for (let x=0;x<w;x++) if (em(x,y)) g.push([x,y]);
  if (!g.length) return [0,[...E,"O desenho esta vazio."],W];
  const cheio = g.length===w*h, tom = c => C[c].tom, L = p => em(p[0],p[1]), tons = new Set(g.map(L));
  if (tons.size===1) return [Math.max(0,100-15*E.length),E,W];
  const avisa = (peso,t) => { perde += peso; W.push(t); };
  const G = grupos(g,V8).sort((a,b)=>b.length-a.length), p1 = G.slice(1).filter(k=>k.length<3), p2 = G.slice(1).filter(k=>k.length>=3);
  if (p1.length) avisa(4,`Pixel perdido, longe do desenho: linha ${lista(p1.map(k=>k[0][1]+1))}. Apague ou encoste.`);
  if (p2.length) avisa(4,`Parte solta do corpo: linhas ${lista(p2.flat().map(p=>p[1]+1))}. Se nao for de proposito, encoste.`);
  const vazio = []; for (let y=0;y<h;y++) for (let x=0;x<w;x++) if (!em(x,y)) vazio.push([x,y]);
  const B = grupos(vazio,V4).filter(k=>k.length<=6&&!temP(s)&&!k.some(([x,y])=>x===0||x===w-1||y===0||y===h-1));
  if (B.length) avisa(4,"Buraco no meio do desenho: "+B.slice(0,5).map(k=>`linha ${d2(k[0][1]+1)} coluna ${k[0][0]+1}`).join("; ")+". Feche, se nao for de proposito.");
  const borda = g.filter(p=>V4.some(([i,j])=>!em(p[0]+i,p[1]+j)));
  const clima = s.clima;
  if (s.contorno && !cheio && !clima){ const ab = borda.filter(p=>tom(L(p))!=="contorno");
    if (ab.length*100>borda.length*6) avisa(8,`Contorno aberto: ${ab.length} pixels da borda sem contorno, nas linhas ${lista(ab.map(p=>p[1]+1))}. Comece e termine cada trecho com K.`); }
  const gr = g.filter(p=>[...V8,[0,0]].every(([i,j])=>{ const c = em(p[0]+i,p[1]+j); return c&&tom(c)==="contorno"; }));
  if (gr.length && !cheio && !clima) avisa(4,`Contorno grosso demais perto da linha ${lista(gr.map(p=>p[1]+1))}. Use 1 pixel, ou 2 onde duas partes se encontram.`);
  const M = {}; for (const p of g){ const k = C[L(p)]; ((M[k.mat]=M[k.mat]||{})[k.tom]=M[k.mat][k.tom]||[]).push(p); }
  for (const m of Object.keys(M).sort()){ const T = ["sombra","meio","luz"].filter(t=>M[m][t]), n = T.reduce((a,t)=>a+M[m][t].length,0);
    if (n>=24 && n*10>=g.length && T.length<2 && !/^(ar ?\d*|aceso|frente)$/.test(m)) avisa(5,`"${m}" esta chapado, com um tom so. Ponha sombra do lado contrario da luz e um pouco de luz.`);
    const a = M[m].luz||[], b = M[m].sombra||[];
    if (a.length>=4 && b.length>=4 && !cheio && !(temP(s)&&["pele","cabelo","calca","bota","lamina","pata","capa"].includes(m))){ const e = s.luz==="cima"?1:0, sm = q=>q.reduce((t,p)=>t+p[e],0), v = sm(a)*b.length-sm(b)*a.length;
      if (s.luz==="direita"?v<=0:v>=0) avisa(6,e===0?`Luz trocada em "${m}": a luz do sprite vem da ${s.luz}, mas a parte clara esta do outro lado.`:`Luz trocada em "${m}": a luz vem de cima, mas a parte clara esta embaixo.`); } }
  const ys = [...new Set(g.map(p=>p[1]))].sort((a,b)=>a-b);
  if (!cheio){ const xs = g.map(p=>p[0]);
    if (Math.max(...xs)-Math.min(...xs)+1>12) for (const [nome,f] of [["esquerdo",Math.min],["direito",Math.max]]){ const e = ys.map(y=>f(...g.filter(p=>p[1]===y).map(p=>p[0])));
      for (let i=0;i<e.length;){ let j = i; while (j+1<e.length && e[j+1]===e[i]) j++;
        if (j-i+1>=9 && (j-i+1)*100>ys.length*50) avisa(4,`Lado ${nome} reto demais, da linha ${d2(ys[i]+1)} a ${d2(ys[j]+1)}. Parece caixa. Entre ou saia 1 pixel em alguma linha.`); i = j+1; } }
    if (ys.length*100<h*70 && !temP(s)) avisa(3,`O desenho usa so ${ys.length} das ${h} linhas. Aumente a figura ou diminua o TAMANHO.`); }
  const n = {}; for (const p of g) n[L(p)] = (n[L(p)]||0)+1;
  const f = brilho(s.fundo), some = Object.keys(n).sort().filter(c=>n[c]>=12&&!["contorno","olho"].includes(tom(c))&&Math.abs(brilho(C[c].hex)-f)<16);
  if (temP(s) && !cheio && !clima && some.reduce((a,c)=>a+n[c],0)*100>45*g.length) avisa(6,"Some no fundo do jogo: roupa escura em fundo escuro. Clareie a roupa, a calca ou a bota com COR.");
  if (some.length && !cheio && !clima && !temP(s)) avisa(4,"Some no fundo do jogo: "+some.map(c=>`${c} (${C[c].mat} ${tom(c)})`).join(", ")+". Clareie essa cor.");
  if (Object.keys(n).length>32) avisa(4,`Cores demais: ${Object.keys(n).length}. Fique com 32 ou menos.`);
  const so = g.length<60 ? [] : g.filter(p=>{ const c = L(p); if (["contorno","olho","brilho"].includes(tom(c))) return false;
    const v = V8.map(([i,j])=>em(p[0]+i,p[1]+j)).filter(Boolean); if (v.includes(c)) return false;
    return v.every(k=>C[k].mat!==C[c].mat)||Math.max(0,...v.filter(k=>tom(k)!=="contorno").map(k=>v.filter(q=>q===k).length))>4; });
  if (clima){ const R = pixels(s).flat().filter(k=>k&&!clima.ar.includes(k)), q = div(R.filter(k=>k===clima.massa).length*100,Math.max(1,R.length));
    if (q<clima.sombra-15) avisa(6,`Claro demais para o estilo travado: ${q}% de sombra, a referencia tem ${clima.sombra}%. Pinte mais partes com sombra.`);
    else if (q>Math.min(97,clima.sombra+15)) avisa(6,`Escuro demais para o estilo travado: ${q}% de sombra, a referencia tem ${clima.sombra}%. Ponha luz em mais beiradas.`); }
  if (temP(s)){ const Z = s.pontos, mt = (x,y) => { const c = em(x,y); return c?C[c].mat:""; }, perto = (k,r,mat) => g.filter(([x,y])=>Math.abs(x+1-Z[k][0])<=r&&Math.abs(y+1-Z[k][1])<=r&&mt(x,y)===mat).length;
    if (Z.olho && Z.cintura && perto("olho",4,"pele")<5) avisa(8,`O rosto sumiu. Deixe pele aparecendo perto da linha ${d2(Z.olho[1])} coluna ${Z.olho[0]}, ou escreva VESTE rosto no fim.`);
    if (Z.mao_frente && Z.mao_tras && !perto("mao_frente",4,"pele") && !perto("mao_tras",4,"pele")) avisa(5,`As maos sumiram. A da frente fica na linha ${d2(Z.mao_frente[1])} coluna ${Z.mao_frente[0]}. Se nao for luva, escreva VESTE maos no fim.`);
    const reta = [], telha = {};
    if (Z.cintura) for (let y=0;y<h;y++) for (let x=0;x<w;){ const m = mt(x,y), i = x; while (x<w && mt(x,y)===m) x++; if (!m || /^(ar ?\d*|aceso|frente|pele)$/.test(m)) continue;
      let n = 0, t = 0; for (let q=i;q<=x;q++){ if (q<x && y+1<h && Z.cintura[1]+4<y+1 && y+1<Z.pe_frente[1]-3 && mt(q,y+1)!==m) n++; else { if (n>=9) reta.push(y+1); n = 0; } if (q>i && q<x && em(q,y)!==em(q-1,y)) t++; }
      if (t>=10) (telha[m]=telha[m]||[]).push(y+1); }
    if (reta.length) avisa(4,`Barra da roupa reta como regua, linha ${lista(reta)}. Pano cai em pontas: suba e desca 1 ou 2 pixels.`);
    for (const m of Object.keys(telha).sort()) if (telha[m].length>=6) avisa(6,`Dobras demais em "${m}", linhas ${lista(telha[m])}. Parece telha. Deixe 2 ou 3 dobras largas e desiguais, saindo do ombro ou do cinto.`); }
  if (so.length>5 && !(clima&&so.length*100<2*g.length)) avisa(4,`${so.length} pixels sozinhos parecem sujeira: `+so.slice(0,8).map(([x,y])=>`linha ${d2(y+1)} coluna ${x+1}`).join("; ")+". Troque pela cor do vizinho.");
  return [Math.max(0,100-15*E.length-perde),E,W];
}
function mapa(s){
  let a = "    ", b = "    "; for (let x=1;x<=s.w;x++){ a += x%10===0?String(div(x,10)%10):" "; b += x%10; }
  return [a,b,...s.L.map((t,y)=>`${d2(y+1)}: ${t}`)].join("\n");
}
function textoLaudo(s){
  const [n,E,W] = laudo(s), r = [`LAUDO DE ${s.nome} (${s.w}x${s.L.length}) - NOTA ${n}/100`,...E.map(e=>"ERRO: "+e),...W.map(a=>"AVISO: "+a)];
  if (E.length) r.push(`O QUE FAZER: conserte os ERROS primeiro. Responda so com um bloco MUDA ${s.nome} e as linhas corrigidas, cada uma somando ${s.w}.`);
  else if (W.length) r.push(`O QUE FAZER: responda so com um bloco MUDA ${s.nome} e as linhas que mudam, cada uma somando ${s.w}. Aviso que for de proposito pode ficar.`);
  else r.push("O QUE FAZER: tecnica em ordem. Agora veja se da para reconhecer a figura e melhore a silhueta.");
  if (temP(s)) r.push("PONTOS DO CORPO (coluna,linha): "+PONTOS.filter(k=>s.pontos[k]).map(k=>`${k} ${s.pontos[k][0]},${s.pontos[k][1]}`).join(" "));
  return [...r,"COMO ESTA AGORA (cada letra e um pixel):",mapa(s)].join("\n");
}

/* ---------- referencia: imagem -> desenho em texto e estilo ---------- */
const dist = (a,b) => { const r = a[0]-b[0], g = a[1]-b[1], z = a[2]-b[2]; return 3*r*r+4*g*g+2*z*z; };
const hexa = c => [0,1,2].map(i=>c[i].toString(16).padStart(2,"0")).join("");
const rle = l => [...l.matchAll(/(.)\1*/g)].map(m=>m[0].length+m[1]).join(" ");
function achaGrade(px,w,h){
  const bordas = (n,m,f) => { const D = new Array(n+1).fill(0), pulo = Math.max(1,div(m,200));
    for (let j=0;j<m;j+=pulo){ let a = f(0,j); for (let i=1;i<n;i++){ const b = f(i,j), d = Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1])+Math.abs(a[2]-b[2])+Math.abs(a[3]-b[3]); if (d>24) D[i] += Math.min(d,240); a = b; } }
    return D; };
  const X = bordas(w,h,(i,j)=>px[j*w+i]), Y = bordas(h,w,(i,j)=>px[i*w+j]), sm = D=>D.reduce((a,b)=>a+b,0), tx = sm(X), ty = sm(Y);
  if (!tx||!ty) return null;
  const pula = (D,k,s) => { let v = 0; for (let i=k;i<D.length;i+=s) v += D[i]; return v; };
  for (let s=Math.min(40,div(Math.min(w,h),8));s>1;s--){ const o = [X,Y].map(D=>maior([...Array(s).keys()],k=>pula(D,k,s)));
    if (pula(X,o[0],s)*100>=90*tx && pula(Y,o[1],s)*100>=90*ty) return [s,o[0],o[1]]; }
  const dobra = (D,n) => Array.from({length:n},(_,i)=>D[i]+D[i+1]+(i?D[i-1]:0)), FX = dobra(X,w), FY = dobra(Y,h);
  const nota = (F,n,t,s) => { let m = [0,0]; for (let o=0;o<Math.floor(s);o++){ let v = 0, p = o; while (p<n){ v += F[Math.floor(p)]; p += s; } if (v>m[0]) m = [v,o]; } return [(m[0]/t-3/s)/(1-3/s),m[1]]; };
  let melhor = [0,null], s = 4;
  while (s<=Math.min(48,Math.min(w,h)/12)){ const a = nota(FX,w,tx,s), b = nota(FY,h,ty,s), v = Math.min(a[0],b[0]); if (v>melhor[0]) melhor = [v,[s,a[1],b[1]]]; s += s*s/(3*Math.max(w,h)); }
  return melhor[0]>.5 ? melhor[1] : gradeFina(X.slice(0,w),Y.slice(0,h));
}
function gradeFina(X,Y){
  const liso = D => D.map((v,i)=>{ const a = Math.max(0,i-7), b = Math.min(D.length,i+8); let t = 0; for (let k=a;k<b;k++) t += D[k]; return v-t/(b-a); });
  const onda = (D,p) => { let a = 0, b = 0; D.forEach((v,i)=>{ const t = 2*Math.PI*i/p; a += v*Math.cos(t); b += v*Math.sin(t); }); return [Math.hypot(a,b),Math.atan2(b,a)]; };
  X = liso(X); Y = liso(Y); const R = [], G = Math.max(X.length,Y.length), g = Math.min(X.length,Y.length); let p = 2.05;
  while (p<6){ if ([2,3].every(k=>Math.abs(p-8/k)>.03)) R.push([Math.min(onda(X,p)[0]/X.length,onda(Y,p)[0]/Y.length),p]); p += p*p/(4*G); }
  if (!R.length) return null; let v; [v,p] = maior(R,r=>r[0]);
  if (v<3*Math.max(0,...R.filter(([,z])=>Math.abs(1/z-1/p)*g>3).map(r=>r[0]))) return null;
  const m = maior([0,-1,1,-2,2,-3,3,-4,4,-5,5,-6,6,-7,7,-8,8,-9,9,-10,10],k=>onda(X,p+k*p*p/(40*G))[0]); p += m*p*p/(40*G);
  const r = v => (v%p+p)%p; return [p,r(onda(X,p)[1]/(2*Math.PI)*p),r(onda(Y,p)[1]/(2*Math.PI)*p)];
}
function media(px,w,h,x0,y0,x1,y1){
  let n = 0, r = 0, g = 0, b = 0, a = 0;
  for (let y=Math.max(0,y0);y<Math.min(h,y1);y++) for (let x=Math.max(0,x0);x<Math.min(w,x1);x++){ const p = px[y*w+x]; r += p[0]*p[3]; g += p[1]*p[3]; b += p[2]*p[3]; a += p[3]; n++; }
  return a ? [div(r,a),div(g,a),div(b,a),div(a,n)] : [0,0,0,0];
}
function encolhe(px,w,h,lim){
  const f = Math.ceil(Math.max(w,h)/lim); if (f<2) return [px,w,h];
  const W = div(w,f), H = div(h,f), R = []; for (let y=0;y<H;y++) for (let x=0;x<W;x++) R.push(media(px,w,h,x*f,y*f,x*f+f,y*f+f)); return [R,W,H];
}
function tiraFundo(I,w,h,tol){
  const n = w*h; if (I.filter(p=>p[3]<128).length*50>n) return [I.map(p=>p[3]>=128),""];
  const B = []; for (let i=0;i<n;i++) if (i%w===0||i%w===w-1||i<w||i>=n-w) B.push(i);
  const T = new Map(); for (const i of B){ const p = I[i], k = (p[0]>>4)*256+(p[1]>>4)*16+(p[2]>>4); if (!T.has(k)) T.set(k,[]); T.get(k).push(p); }
  const G0 = T.get(maior([...T.keys()].sort((a,b)=>a-b),k=>T.get(k).length)), c = [0,1,2].map(j=>div(G0.reduce((s,p)=>s+p[j],0),G0.length));
  const pilha = B.filter(i=>dist(I[i],c)<tol);
  if (pilha.length*100<55*B.length) return [new Array(n).fill(true),"O fundo dessa imagem tem muita coisa. Recorte so a figura, ou use uma imagem de fundo liso."];
  let fig = new Array(n).fill(true); for (const i of pilha) fig[i] = false;
  while (pilha.length){ const i = pilha.pop(), x = i%w, y = div(i,w); for (const [a,b] of V4) if (x+a>=0&&x+a<w&&y+b>=0&&y+b<h){ const j = i+a+b*w; if (fig[j]&&dist(I[j],c)<tol){ fig[j] = false; pilha.push(j); } } }
  if (Math.max(...c)-Math.min(...c)>120) fig = fig.map((f,i)=>f&&dist(I[i],c)>=14000);
  const P = []; for (let i=0;i<n;i++) if (fig[i]) P.push([i%w,div(i,w)]);
  const G = grupos(P,V8); if (!G.length) return [new Array(n).fill(true),"A figura tem a mesma cor do fundo. Use um fundo de outra cor."];
  const m = G.reduce((a,g)=>Math.max(a,g.length),0); for (const g of G) if (g.length*50<m) for (const [x,y] of g) fig[y*w+x] = false;
  return [fig,""];
}
function paleta(P,n){
  const H = new Map(); for (const p of P){ const k = (p[0]>>3)*1024+(p[1]>>3)*32+(p[2]>>3); let t = H.get(k); if (!t) H.set(k,t=[0,0,0,0]); t[0]++; t[1] += p[0]; t[2] += p[1]; t[3] += p[2]; }
  const C = [...H.keys()].sort((a,b)=>a-b).map(k=>{ const t = H.get(k); return [t[0],[div(t[1],t[0]),div(t[2],t[0]),div(t[3],t[0])]]; }), I = [...C.keys()];
  let L = [maior(C,t=>t[0])[1]], M = C.map(([,c])=>dist(c,L[0]));
  while (L.length<n){ const i = maior(I,i=>Math.sqrt(C[i][0])*Math.min(M[i],12000)); if (M[i]<420) break; L.push(C[i][1]); M = M.map((m,k)=>Math.min(m,dist(C[k][1],C[i][1]))); }
  for (let r=0;r<6;r++){ const S = L.map(()=>[0,0,0,0]); for (const [q,c] of C){ const t = S[menor([...L.keys()],i=>dist(c,L[i]))]; t[0] += q; for (const j of [0,1,2]) t[j+1] += c[j]*q; }
    L = L.map((c,i)=>S[i][0]?[1,2,3].map(j=>div(S[i][j],S[i][0])):c); }
  const R = [], ja = new Set(); for (const c of L){ const i = maior(I,i=>C[i][0]/(200+dist(C[i][1],c))); if (!ja.has(i)){ ja.add(i); R.push(C[i][1]); } }
  return R;
}
function familiaCor(c){
  const a = Math.max(...c.slice(0,3)), b = Math.min(...c.slice(0,3)); if ((a-b)*100<16*a||a-b<14) return "cinza";
  const [r,g,z] = c; let m = a===r?(g-z)*60/(a-b):a===g?120+(z-r)*60/(a-b):240+(r-g)*60/(a-b); m = (m+360)%360;
  for (const [l,n] of [[14,"vermelho"],[42,"marrom"],[70,"amarelo"],[165,"verde"],[195,"ciano"],[250,"azul"],[292,"roxo"],[335,"rosa"]]) if (m<l) return n;
  return "vermelho";
}
function nativo(px,w,h){
  let g = achaGrade(px,w,h), I, W, H; if (!g && w<=128 && h<=128) g = [1,0,0];
  if (g){ let [s,ox,oy] = g; ox = ox>=s*.4?ox-s:ox; oy = oy>=s*.4?oy-s:oy; W = Math.trunc((w-ox)/s+.5); H = Math.trunc((h-oy)/s+.5); const f = s*.26;
    const centro = (k,o) => { const m = o+(k+.5)*s, a = Math.trunc(m-f); return [a,Math.max(Math.trunc(m+f),a+1)]; };
    if (W*H>90000) g = null;
    else { I = []; for (let y=0;y<H;y++){ const [a,b] = centro(y,oy); for (let x=0;x<W;x++){ const [c,d] = centro(x,ox); I.push(s===1?px[y*w+x]:media(px,w,h,c,a,d,b)); } } } }
  if (!g) [I,W,H] = encolhe(px,w,h,420);
  return [I,W,H,g];
}
/* ---------- estilo travado: le o clima da cena e acende qualquer desenho com ele ---------- */
const quente = c => c[0]>c[2]+6, viva = c => Math.max(c[0],c[1],c[2])-Math.min(c[0],c[1],c[2]);
const cmpT = (a,b) => a<b?-1:a>b?1:0, somaN = L => L.reduce((a,d)=>a+d.n,0);
function leClima(I,W,H,nome="ref"){
  const P = I.filter(p=>p[3]>=128), n = P.length; if (!n) return null;
  const L = paleta(P,16), H0 = new Map(); for (const p of P){ const k = (p[0]>>4)*256+(p[1]>>4)*16+(p[2]>>4); let t = H0.get(k); if (!t) H0.set(k,t=[0,0,0,0]); t[0]++; for (const j of [0,1,2]) t[j+1] += p[j]; }
  const raras = [...H0.keys()].sort((a,b)=>a-b).map(k=>H0.get(k)).filter(t=>t[0]>=Math.max(3,div(n,2500))).map(t=>[1,2,3].map(j=>div(t[j],t[0])));
  for (const c of raras.filter(c=>viva(c)>=60).sort((a,b)=>viva(b)-viva(a)||a[0]-b[0]||a[1]-b[1]||a[2]-b[2])) if (L.length<24 && Math.min(...L.map(d=>dist(c,d)))>9000) L.push(c);
  const K = [...L.keys()], memo = new Map(), T = I.map(p=>{ if (p[3]<128) return -1; const k = p[0]*65536+p[1]*256+p[2]; if (!memo.has(k)) memo.set(k,menor(K,q=>dist(p,L[q]))); return memo.get(k); });
  const D = new Map(), em = (x,y,k) => x>=0&&x<W&&y>=0&&y<H?T[y*W+x]:k;
  T.forEach((k,i)=>{ if (k<0) return; const x = i%W, y = div(i,W); let d = D.get(k); if (!d) D.set(k,d={n:0,fino:0,sx:0,sy:0,P:[]}); d.n++; d.sx += x; d.sy += y; d.P.push([x,y]);
    if ([[1,0],[0,1]].some(([a,b])=>em(x-a,y-b,k)!==k&&(em(x+a,y+b,k)!==k||em(x+2*a,y+2*b,k)!==k))) d.fino++; });
  for (const [k,d] of D) Object.assign(d,{mancha:div(d.n,grupos(d.P,V8).length),hex:hexa(L[k]),fino:div(d.fino*100,d.n),b:brilho(hexa(L[k])),c:L[k]});
  const muito = (a,b) => b.n-a.n||cmpT(a.hex,b.hex), claro = (a,b) => a.b-b.b||cmpT(a.hex,b.hex), V = [...D.values()].sort(muito), escuras = V.filter(d=>d.b<62), escuro = div(somaN(escuras)*100,n);
  const massa = escuras[0]||[...V].sort(claro)[0], resto = V.filter(d=>d!==massa);
  let aceso = resto.filter(d=>d.b>=170&&viva(d.c)>=40&&d.n*25<=n).sort((a,b)=>viva(b.c)-viva(a.c)||cmpT(a.hex,b.hex)).slice(0,1);
  if (aceso.length) aceso = [...aceso,...resto.filter(d=>d!==aceso[0]&&d.b>aceso[0].b-8&&d.n*25<=n).sort((a,b)=>b.b-a.b||cmpT(a.hex,b.hex)).slice(0,1)];
  let ar = resto.filter(d=>!aceso.includes(d)&&d.fino<50&&d.mancha>=12&&d.n*50>=n&&d.b>massa.b+12).sort(muito).slice(0,4).sort(claro);
  if (ar.length<2) ar = [...ar,...resto.filter(d=>!ar.includes(d)&&!aceso.includes(d)&&d.b>massa.b+12).sort((a,b)=>b.n*b.mancha-a.n*a.mancha||cmpT(a.hex,b.hex)).slice(0,2-ar.length)].sort(claro);
  if (ar.length<3 && ar.length && ar[0].b>massa.b+24) ar = [{hex:hexa([0,1,2].map(i=>div(ar[0].c[i]+2*massa.c[i],3)))},...ar];
  let borda = resto.filter(d=>!aceso.includes(d)&&!(aceso.length&&dist(d.c,aceso[aceso.length-1].c)<4000)&&d.n*250>=n&&d.b>massa.b+8&&(d.fino>=27||d.mancha<12));
  if (!borda.length) borda = resto.filter(d=>!aceso.includes(d)).slice(0,3); if (!borda.length) borda = [massa]; borda.sort(claro);
  const q = borda.filter(d=>quente(d.c)), f = borda.filter(d=>!quente(d.c));
  let [luz,fria] = (aceso.length?quente(aceso[0].c):somaN(q)>=somaN(f))?[q,f]:[f,q];
  if (!luz.length||!fria.length||Math.max(...borda.map(d=>d.c[0]-d.c[2]))<24||Math.max(...borda.map(d=>d.c[2]-d.c[0]))<14){ luz = borda; fria = []; }
  const nl = somaN([...luz,...fria]), foco = aceso.length?aceso:[[...V].sort(claro).pop()], m = somaN(foco), fx = div(foco.reduce((a,d)=>a+d.sx,0)*100,m*W), fy = div(foco.reduce((a,d)=>a+d.sy,0)*100,m*H), hx = L => L.map(d=>d.hex);
  return {nome,massa:massa.hex,ar:hx(ar),luz:hx(luz).slice(-5),fria:hx(fria).slice(-4),aceso:hx(aceso),sombra:Math.max(25,Math.min(94,div(massa.n*100,Math.max(1,massa.n+nl)))),escuro,
    lado:fx>57?"direita":fx<43?"esquerda":"cima",foco:[fx,fy],w:W,h:H,cores:V.filter(d=>d.n*250>=n).length};
}
function eSprite(I,W,H){
  const [fig,aviso] = tiraFundo(I,W,H,1500); if (aviso||!fig.some(Boolean)) return false;
  let b = 0, n = 0; fig.forEach((f,i)=>{ if (i%W===0||i%W===W-1||i<W||i>=W*H-W){ n++; if (f) b++; } }); return b*100<=8*n;
}
function leEstilo(px,w,h,nome){
  const [I,W,H,g] = nativo(px,w,h);
  if (!eSprite(I,W,H)){ const c = leClima(I,W,H,nome); if (c && c.escuro>=35) return {...c,tipo:"clima",linhas:linhaClima(c),grade:g?g[0]:0}; }
  const r = importa(px,w,h,nome); if (!r.texto) return null;
  const e = r.estilo, t = textoEstilo(e,"",le(r.texto).S[nome]).split("\n");
  return {tipo:"sprite",nome,linhas:t.slice(-2).join("\n"),texto:t.slice(1,-3).join("\n"),massa:"",ar:[],luz:e.cores,fria:[],aceso:[],sombra:0,escuro:0,lado:e.luz,w:r.w,h:r.h,cores:e.cores.length,grade:r.grade};
}
const faixaDe = (L,u="") => { const a = Math.min(...L), b = Math.max(...L); return a===b?`${a}${u}`:`${a}${u} a ${b}${u}`; };
function textoTrava(L,i=0){
  const c = L[i], C = L.filter(q=>q.tipo==="clima"), igual = [], muda = [];
  if (C.length===L.length) igual.push(`Sombra manda: ${faixaDe(L.map(q=>q.escuro),"%")} da imagem é escuro.`,"Sem contorno: a figura aparece porque o ar atrás dela é mais claro.","Só a beirada do lado da luz acende.");
  else if (C.length) muda.push("Umas são cena escura, outras são personagem solto e claro.");
  (Math.max(...L.map(q=>q.cores))<=16?igual:muda).push(`Cores: ${faixaDe(L.map(q=>q.cores))}.`);
  const T = L.map(q=>q.w).sort((a,b)=>a-b), m = T[div(T.length,2)], z = Math.min(128,m);
  if (T[T.length-1]*10>T[0]*14) muda.push(`Tamanho do pixel: larguras de ${L.map(q=>q.w).join(", ")} pixels. Fiquei com ${m}.`);
  if (new Set(L.map(q=>q.lado)).size>1) muda.push("Lado da luz: "+L.map(q=>q.lado).join(", ")+`. Fiquei com ${c.lado}.`);
  if (L.length>1) muda.push(`Cor: cada uma tem a sua. Fiquei com a da imagem ${i+1}.`);
  const r = ["ESTILO TRAVADO (vale para tudo: gente, bicho, item, predio, cenario)"];
  if (c.tipo==="clima") r.push("- O programa pinta as cores, a sombra e a luz sozinho. Voce cuida da FORMA e diz o que e sombra, meio e luz.",`- Escreva LUZ ${c.lado} e CONTORNO nao.`,
    `- Sombra ocupa uns ${c.sombra}% de cada figura. Pinte de sombra tudo que esta de costas para a luz. Use luz so na beirada e em poucos riscos por dentro.`,
    "- A silhueta precisa ser reconhecida toda preta. Faca pontas, vaos e beiradas irregulares.",`- Cena inteira: ate ${z} de largura. Pessoa de pe numa cena assim: uns ${div(z*3,4)} de altura; sprite de jogo: metade disso.`,
    "- Cenario leva ar atras: ar1 longe e escuro, ar2, ar3, ar4 claro, perto da luz. Janela, fogo e magia: aceso. O que esta bem na frente: frente.");
  else r.push(c.texto);
  r.push("- Comece a resposta com estas linhas, sem mudar nada:",c.linhas); return [c.linhas,r.join("\n"),igual,muda];
}
const linhaClima = c => `CLIMA ${c.nome} MASSA ${c.massa} AR ${c.ar.join(" ")} LUZ ${c.luz.join(" ")} FRIA ${c.fria.join(" ")||"nao"} ACESO ${c.aceso.join(" ")||"nao"} SOMBRA ${c.sombra}`;
function deClima(up){
  const P = up.split(/\s+/), c = {nome:P[1].toLowerCase(),massa:"",ar:[],luz:[],fria:[],aceso:[],sombra:70}; let k = "";
  for (const p of P.slice(2)){ if (["MASSA","AR","LUZ","FRIA","ACESO","SOMBRA"].includes(p)) k = p.toLowerCase();
    else if (k==="sombra") c[k] = /^\d+$/.test(p)?Math.max(10,Math.min(int(p),97)):70;
    else if (/^[0-9A-F]{6}$/.test(p)){ if (k==="massa") c[k] = p.toLowerCase(); else if (k) c[k].push(p.toLowerCase()); } }
  return c.massa&&(c.luz.length||c.ar.length)?c:null;
}
function forca(c){ let t = [...c.luz,...c.fria].map(rgb); if (!t.length) t = [rgb(c.massa)]; return Math.max(22,Math.min(62,14+div(t.reduce((a,v)=>a+div(viva(v)*100,Math.max(1,...v)),0),t.length))); }
function tinge(h,m,f){
  const a = rgb(h), b = rgb(m); if (viva(b)*100<34*Math.max(...b)) return h;
  const k = Math.max(1,brilho(m)), v = b.map(z=>Math.min(255,div(z*Math.max(brilho(h),24),k))); return hexa(a.map((x,i)=>div(x*(100-f)+v[i]*f,100)));
}
function acende(s){
  const C = s.cores, L = s.L, w = s.w, h = L.length, c = s.clima, lado = s.luz==="esquerda"?-1:1, em = (x,y) => x>=0&&x<w&&y>=0&&y<h?C[L[y][x]]:undefined;
  const ar = k => { const m = k&&k.mat.match(/^ar ?(\d*)$/); return m?int(m[1]||"1")||1:0; }, solido = k => !!k&&!ar(k)&&k.mat!=="aceso", ult = L=>L[L.length-1];
  const aberto = (x,y,a,b) => { const k = em(x+a,y+b); return !solido(k)||k.tom==="contorno"&&!solido(em(x+2*a,y+2*b)); };
  const nar = Math.max(1,...Object.values(C).map(ar)), R = L.map(()=>new Array(w).fill("")), N = [], PESO = {sombra:0,meio:20,luz:60,brilho:100}, fa = c.aceso.length?c.aceso:c.ar.length?[ult(c.ar)]:c.luz.slice(-1);
  for (let y=0;y<h;y++) for (let x=0;x<w;x++){ const k = em(x,y); if (!k) continue; const a = ar(k);
    if (a) R[y][x] = c.ar.length?c.ar[div((a-1)*(c.ar.length-1),Math.max(1,nar-1))]:c.massa;
    else if (k.mat==="aceso") R[y][x] = ["luz","brilho"].includes(k.tom)?ult(fa):fa[0];
    else if (k.mat==="frente"||k.tom==="contorno"||k.tom==="olho") R[y][x] = k.mat==="frente"&&k.tom==="luz"&&c.luz.length?c.luz[0]:c.massa;
    else { let v = PESO[k.tom]; if (k.tom!=="sombra") v += (aberto(x,y,lado,0)?40:aberto(x+lado,y,lado,0)?15:0)+(aberto(x,y,0,-1)?25:0)+(k.mat==="pele"?45:0);
      else if (c.fria.length&&aberto(x,y,-lado,0)) v = -1;
      N.push([x,y,v]); } }
  if (!N.length) return R;
  const quanto = {}; for (const [,,v] of N) quanto[Math.max(0,v)] = (quanto[Math.max(0,v)]||0)+1;
  const Vs = Object.keys(quanto).map(Number).sort((a,b)=>a-b); let corte = 0, soma = 0, melhor = 999, ac = 0;
  for (const v of Vs){ soma += quanto[v]; const d = Math.abs(div(soma*100,N.length)-c.sombra); if (d<=melhor){ corte = v; melhor = d; } }
  const acima = Vs.filter(v=>v>corte), tot = acima.reduce((a,v)=>a+quanto[v],0), passo = {}, memo = {}, fc = forca(c); for (const v of acima){ passo[v] = div(ac*100,Math.max(1,tot)); ac += quanto[v]; }
  for (const [x,y,v] of N){
    if (v<0){ R[y][x] = (y*7+x*3)%11?c.fria[Math.min(1,c.fria.length-1)]:c.massa; continue; }
    if (v<=corte||!c.luz.length){ R[y][x] = c.massa; continue; }
    const k = em(x,y), meio = (Object.values(C).find(q=>q.mat===k.mat&&q.tom==="meio")||k).hex, t = meio+passo[v];
    if (!memo[t]){ const m = rgb(meio), f = c.fria.length&&viva(m)*100>=20*Math.max(...m)&&quente(m)!==quente(rgb(ult(c.luz)))?c.fria:c.luz; memo[t] = tinge(f[Math.min(f.length-1,div(passo[v]*f.length,100))],meio,fc); }
    R[y][x] = memo[t]; }
  return R;
}
function importa(px,w,h,nome="ref",altura=0,cores=0,fundo=true,contorno=true){
  const nada = {texto:"",estilo:null,grade:0,aviso:"Nao achei nenhuma figura nessa imagem.",w:0,h:0};
  const [I,W,H,g] = nativo(px,w,h);
  const [fig,aviso] = fundo ? tiraFundo(I,W,H,g?1500:7000) : [I.map(p=>p[3]>=128),""], P = []; for (let i=0;i<W*H;i++) if (fig[i]) P.push(i);
  if (!P.length) return nada;
  let x0 = W, x1 = 0; for (const i of P){ x0 = Math.min(x0,i%W); x1 = Math.max(x1,i%W+1); }
  const y0 = div(P[0],W), y1 = div(P[P.length-1],W)+1, bw = x1-x0, bh = y1-y0; let N, M, L, T;
  if (g && !altura && Math.max(bw,bh)<=126){ N = bw; M = bh; L = paleta(P.map(i=>I[i]),cores||32); const K = [...L.keys()]; T = [];
    for (let y=y0;y<y1;y++){ const t = []; for (let x=x0;x<x1;x++) t.push(fig[y*W+x]?menor(K,k=>dist(I[y*W+x],L[k])):-1); T.push(t); } }
  else { M = altura||48; N = Math.max(1,div(bw*M*2+bh,bh*2)); const z = Math.max(N,M); if (z>126){ N = Math.max(1,div(N*126,z)); M = Math.max(1,div(M*126,z)); }
    let dentro = P.filter(i=>!(i%W>0&&i%W<W-1&&div(i,W)>0&&div(i,W)<H-1)||V4.every(([a,b])=>fig[i+a+b*W])); if (!dentro.length) dentro = P;
    L = paleta(dentro.map(i=>I[i]),cores||16); const K = [...L.keys()], bom = new Set(dentro), Q = new Map(), memo = new Map(), escura = L.map(c=>brilho(hexa(c))<60);
    for (const i of P){ const c = I[i], k = c[0]*65536+c[1]*256+c[2]; if (!memo.has(k)) memo.set(k,menor(K,q=>dist(c,L[q]))); Q.set(i,memo.get(k)); }
    T = []; for (let y=0;y<M;y++){ const a = y0+div(y*bh,M), b = Math.max(a+1,y0+div((y+1)*bh,M)), t = [];
      for (let x=0;x<N;x++){ const c = x0+div(x*bw,N), d = Math.max(c+1,x0+div((x+1)*bw,N)), V = {}; let n = 0, cheio = 0;
        for (let j=a;j<b;j++) for (let i=j*W+c;i<j*W+d;i++){ n++; if (fig[i]){ cheio++; const k = Q.get(i); V[k] = (V[k]||0)+(escura[k]?3:2)*(bom.has(i)?4:1); } }
        t.push(cheio*2>=n?maior(Object.keys(V).map(Number).sort((p,q)=>p-q),k=>V[k]):-1); } T.push(t); } }
  const em = (x,y) => x>=0&&x<N&&y>=0&&y<M ? T[y][x] : -1, crescente = L=>[...new Set(L)].sort((a,b)=>a-b);
  if (!g||altura) for (let r=0;r<2;r++) for (let y=0;y<M;y++) for (let x=0;x<N;x++){ const v = V8.map(([a,b])=>em(x+a,y+b)), q = k=>v.filter(z=>z===k).length, k = maior(crescente(v),q), c = T[y][x];
    if (!v.includes(c) && q(k)>4 && (c<0||k<0||dist(L[c],L[k])<30000)) T[y][x] = k; }
  const borda = [], uso = {}; for (let y=0;y<M;y++) for (let x=0;x<N;x++) if (T[y][x]>=0){ uso[T[y][x]] = (uso[T[y][x]]||0)+1; if (V4.some(([a,b])=>em(x+a,y+b)<0)) borda.push([x,y]); }
  const chaves = () => Object.keys(uso).map(Number).sort((a,b)=>a-b); if (!chaves().length) return nada;
  const br = k=>brilho(hexa(L[k])), esc = borda.filter(([x,y])=>br(T[y][x])<62); let tem = esc.length*100>=60*borda.length?"colorido":"";
  let cont = tem ? maior(chaves(),k=>esc.filter(([x,y])=>T[y][x]===k).length) : -1;
  if (tem && borda.filter(([x,y])=>T[y][x]===cont).length*100>=90*borda.length) tem = "sim";
  if (!tem && contorno && !g){ const v = n=>new Array(n).fill(-1); T = [v(N+2),...T.map(l=>[-1,...l,-1]),v(N+2)]; N += 2; M += 2; const F = [];
    for (let y=0;y<M;y++) for (let x=0;x<N;x++) if (T[y][x]<0&&V4.some(([a,b])=>em(x+a,y+b)>=0)) F.push([x,y]);
    const e = L[menor(chaves(),br)]; L.push([8,5,16].map((q,i)=>div(e[i]*45,100)+q)); cont = L.length-1; uso[cont] = F.length; tem = "sim"; for (const [x,y] of F) T[y][x] = cont; }
  const fam = {}; for (const k of chaves()) if (k!==cont) (fam[familiaCor(L[k])] = fam[familiaCor(L[k])]||[]).push(k);
  const ordemL = "ABCDEFGHIJLMNOPQRSTUVXYZabcdefghijklmnopqrstuvwyz", letra = {}, linhas = []; let n = 0;
  if (cont>=0){ letra[cont] = "K"; linhas.push(`K ${hexa(L[cont])} contorno`); }
  for (const f of Object.keys(fam).sort()){ const ks = fam[f].sort((a,b)=>br(a)-br(b)||a-b), p = []; for (let i=0;i<ks.length;i+=3) p.push(ks.slice(i,i+3));
    p.forEach((t,i)=>{ const suf = p.length===1?"":i===0?"escuro":i===p.length-1?"claro":"medio"+(p.length>3?"abcdefgh"[i-1]:""), nm = [["meio"],["sombra","meio"],["sombra","meio","luz"]][t.length-1];
      t.forEach((k,j)=>{ letra[k] = ordemL[n++%ordemL.length]; linhas.push(`${letra[k]} ${hexa(L[k])} ${f}${suf} ${nm[j]}`); }); }); }
  const cl = []; T.forEach((l,y)=>l.forEach((k,x)=>{ if (k>=0&&k!==cont) cl.push([x,y,br(k)]); })); if (!cl.length) cl.push([0,0,0]); cl.sort((a,b)=>a[2]-b[2]||a[1]-b[1]||a[0]-b[0]);
  const q = Math.max(1,div(cl.length,4)), sx = L=>L.reduce((a,t)=>a+t[0],0), dx = div((sx(cl.slice(-q))-sx(cl.slice(0,q)))*100,q*N), luz = dx>7?"direita":dx<-7?"esquerda":"cima";
  const total = chaves().reduce((a,k)=>a+uso[k],0), C = {}; T.forEach((l,y)=>l.forEach((k,x)=>{ if (k>=0) (C[k]=C[k]||[]).push([x,y]); }));
  const manchas = Object.values(C).reduce((a,p)=>a+grupos(p,V8).length,0);
  return {texto:[`SPRITE ${nome}`,`TAMANHO ${N}x${M}`,`LUZ ${luz}`,`CONTORNO ${tem==="sim"?"sim":"nao"}`,"CORES SO ESTAS",...linhas,"DESENHO",...T.map((l,y)=>`${d2(y+1)}: ${rle(l.map(k=>letra[k]||".").join(""))} = ${N}`),"FIM"].join("\n"),
    estilo:{w:N,h:M,luz,contorno:tem,linha:tem?hexa(L[cont]):"",cores:chaves().sort((a,b)=>br(a)-br(b)||a-b).map(k=>hexa(L[k])),larguras:T.map(l=>l.filter(k=>k>=0).length),tons:Object.keys(fam).length?Math.max(...Object.values(fam).map(v=>v.length)):1,mancha:div(total*10,Math.max(1,manchas))},
    grade:g?g[0]:0,aviso,w:N,h:M};
}
function padrao(s){
  const C = s.cores, L = s.L, w = s.w, h = L.length, r = [], P = [], em = (x,y) => { const c = x>=0&&x<w&&y>=0&&y<h?L[y][x]:"."; return C[c]?C[c].hex:""; };
  const soma1 = (q,k) => q[k] = (q[k]||0)+1, ord = q => Object.keys(q).sort(), cmp = (a,b) => a<b?-1:a>b?1:0;
  for (let y=0;y<h;y++) for (let x=0;x<w;x++) if (em(x,y)) P.push([x,y]);
  r.push("- Cor mais comum na borda: "+[["esquerda",-1,0],["direita",1,0],["cima",0,-1],["baixo",0,1]].map(([nome,a,b])=>{ const q = {}; for (const [x,y] of P) if (!em(x+a,y+b)) soma1(q,em(x,y)); return `${nome} ${ord(q).length?maior(ord(q),k=>q[k]):""}`; }).join(", ")+".");
  for (const [nome,d] of [["esquerdo",1],["direito",-1]]){ const q = {}; let n = 0;
    for (let y=0;y<h;y++){ let X = []; for (let x=0;x<w;x++) if (em(x,y)) X.push(x); if (d<0) X.reverse(); if (X.length<6) continue; n++; const a = em(X[1],y), b = em(X[2],y); if (b && brilho(a)-brilho(b)>=12) soma1(q,a); }
    if (n>0 && Object.values(q).reduce((a,b)=>a+b,0)*4>=n) r.push(`- Filete de luz: 1 pixel mais claro colado no contorno do lado ${nome}. Cores: `+Object.keys(q).sort((a,b)=>q[b]-q[a]||cmp(a,b)).slice(0,3).join(", ")+"."); }
  const ct = {}, fam = {}; for (const [x,y] of P) soma1(ct,em(x,y)); for (const k in ct) (fam[familiaCor(rgb(k))] = fam[familiaCor(rgb(k))]||[]).push(k);
  r.push("- Tons de cada cor, do escuro para o claro, com quanto ocupam:"); const tot = f => fam[f].reduce((a,k)=>a+ct[k],0);
  for (const f of Object.keys(fam).sort((a,b)=>tot(b)-tot(a)||cmp(a,b))) r.push(`  ${f}: `+fam[f].sort((a,b)=>brilho(a)-brilho(b)||cmp(a,b)).map(k=>`${k} (${div(ct[k]*100,P.length)}%)`).join(" > "));
  let deg = 0, n = 0, trechos = 0;
  for (let y=0;y<h;y++) for (let x=0;x<w;x++){ const a = em(x,y), b = em(x+1,y); if (a&&a!==b) trechos++;
    if (a&&b&&a!==b){ const p = Math.min(brilho(a),brilho(b)), g = Math.max(brilho(a),brilho(b)); if (p>=40&&familiaCor(rgb(a))===familiaCor(rgb(b))){ deg += div(p*100,g); n++; } } }
  deg = n>7?Math.max(45,Math.min(80,div(deg,n))):58;
  r.push(`- Degrau entre tons vizinhos: o mais escuro tem ${deg}% da claridade do outro.`,`- Trecho medio de uma cor na linha: ${div(div(P.length*10,Math.max(1,trechos)),10)} pixels.`);
  const olhos = []; for (const g of grupos(P.filter(([x,y])=>brilho(em(x,y))<50),V4)){ const xs = g.map(p=>p[0]), ys = g.map(p=>p[1]), x0 = Math.min(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys), lx = Math.max(...xs)-x0+1, ly = y1-y0+1;
    if (g.length>9||lx>3||ly>5||g.length<lx*ly||y1*100>h*65) continue; const S = new Set(g.map(p=>p[0]+p[1]*1000)), v = []; for (const [x,y] of g) for (const [a,b] of V4) if (!S.has(x+a+(y+b)*1000)) v.push(em(x+a,y+b));
    if (v.every(Boolean) && v.reduce((a,c)=>a+brilho(c),0)>110*v.length) olhos.push(`${lx} de largura por ${ly} de altura na linha ${y0+1}, coluna ${x0+1}`); }
  if (olhos.length) r.push("- Olho: "+olhos.slice(0,3).join("; ")+".");
  return [r,deg];
}
function textoEstilo(e,mp="",s=null){
  const [pad,deg] = s?padrao(s):[[],58];
  const r = ["ESTILO DA REFERENCIA (siga em tudo que desenhar)",`- Tamanho da figura: ${e.w} de largura por ${e.h} de altura. Personagem novo tem altura parecida.`,
    "- Contorno: "+({sim:`1 pixel, cor ${e.linha}.`,colorido:"colorido: 1 pixel, mais escuro que a parte que ele cerca. A Oficina faz sozinha; escreva K.","":"nao tem. Escreva CONTORNO nao no desenho."})[e.contorno],
    e.luz!=="cima"?`- Luz: vem da ${e.luz}.`:"- Luz: vem de cima.",`- Ate ${e.tons} tons na mesma familia de cor.`,
    `- Detalhe: cada mancha de cor tem em media ${div(e.mancha,10)} pixels. `+(e.mancha>=90?"Manchas grandes e limpas.":e.mancha>=50?"Manchas medias.":"Bastante detalhe miudo."),
    "- Largura de cada linha da figura, de cima para baixo: "+e.larguras.join(" "),...pad,"- Comece a resposta com estas linhas, sem mudar nada:","PALETA "+e.cores.join(" "),`ESTILO contorno ${e.contorno==="colorido"?"colorido":"normal"} tons ${deg}`];
  if (mp) r.push("","MAPA DA REFERENCIA (cada letra e um pixel; ponto e vazio). Estude proporcao, sombra e detalhe.","Crie um personagem NOVO com esse jeito. Nao repita o mesmo personagem.",mp);
  return r.join("\n");
}
