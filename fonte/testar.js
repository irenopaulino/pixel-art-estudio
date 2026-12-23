// confere se fonte/nucleo.js e scripts/oficina.py dao o mesmo resultado
const fs=require('fs'),cp=require('child_process'),os=require('os'),path=require('path');process.chdir(path.join(__dirname,'..'));const T=fs.mkdtempSync(path.join(os.tmpdir(),'oficina-'))+'/';eval(fs.readFileSync('fonte/nucleo.js','utf8')+';globalThis.X={le,textoLaudo,mapa}');
const d='.claude/skills/pixel-art-estudio/bases/',B=X.le(fs.readdirSync(d).sort().map(f=>fs.readFileSync(d+f,'utf8')).join('\n'));
const A=process.argv.length>2?process.argv.slice(2):['bases/','exemplos/'].flatMap(p=>{const q=d.replace('bases/',p);return fs.readdirSync(q).map(f=>q+f)}).filter(f=>!f.endsWith('/roupas.txt')).concat('fonte/teste_torto.txt');
let ruim=0,tot=0;for(const f of A){const r=X.le(fs.readFileSync(f,'utf8')+'\nFIM',B),S=Object.values(r.S).filter(s=>s.nova);
const a=[...r.E.map(e=>'ERRO: '+e),S.map(X.textoLaudo).join('\n\n'),''].join('\n'),b=cp.spawnSync('python3',['-B','.claude/skills/pixel-art-estudio/scripts/oficina.py','laudo',f,'--so',S.map(s=>s.nome).join(',')],{encoding:'utf8'});
tot++;if(b.stderr||a!==b.stdout){ruim++;fs.writeFileSync(T+'js.out',a);fs.writeFileSync(T+'py.out',b.stdout);console.log('DIFERENTE',f,b.stderr.slice(-400));console.log(cp.spawnSync('diff',[T+'js.out',T+'py.out'],{encoding:'utf8'}).stdout.slice(0,900))}}
for(const f of A){const r=X.le(fs.readFileSync(f,'utf8')+'\nFIM',B),o={};for(const [n,a] of Object.entries(r.A))if(a.nova&&a.q.length)o[n]=a.q;
if(!Object.values(r.S).some(s=>s.nova))continue;const e=cp.spawnSync('python3',['-B','.claude/skills/pixel-art-estudio/scripts/oficina.py','exportar',f,'-o',T+'x.png'],{encoding:'utf8'});if(e.stderr){ruim++;console.log(e.stderr.slice(-300));continue}
const j=JSON.parse(fs.readFileSync(T+'x.json','utf8')).animacoes,q={};for(const n in j)q[n]=j[n].map(k=>[k.sprite,k.ms,k.dx,k.sobe]);const z=t=>JSON.stringify(Object.keys(t).sort().map(k=>[k,t[k]]));if(z(o)!==z(q)){ruim++;console.log('ANIM',f,z(o).slice(0,300),z(q).slice(0,300))}}
console.log(tot,'textos,',ruim,'diferentes');process.exitCode=ruim?1:0;
