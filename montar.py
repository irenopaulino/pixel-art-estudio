#!/usr/bin/env python3
"""Refaz COLE-NA-IA.txt, guia/MANUAL.txt e oficina.html a partir de fonte/ e das bases."""
import json, os, re, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0,'.claude/skills/pixel-art-estudio/scripts'); sys.dont_write_bytecode=True
import oficina as o
B=o.bases(); S=B['S']
def linhas(n,rot):
    return '\n'.join(f'{i+1:02d}: '+' '.join(f'{len(m[0])}{m[1]}' for m in re.finditer(r'(.)\1*',l))+f' = {len(l)}' for i,l in enumerate(S[n]['L']))
DESC=dict(chapeu_mago='chapéu pontudo de mago, com faixa',coroa='coroa dourada com joias',elmo='elmo de cavaleiro com pluma',barba='barba branca',
 cabelo_longo='rabo de cabelo comprido atrás (usa a cor do cabelo)',orelhas='orelhas de gato no alto da cabeça (usam a cor do cabelo)',oculos='óculos escuros ou máscara',
 capa='capa atrás do corpo',espada_mao='espada na mão da frente',cajado='cajado com joia na mão da frente',escudo='escudo no braço da frente')
NEUTRA=('cinto','mochila','alca','vestido','cabelo_longo','barba','rosto','maos','luvas')
HOJE=('sapato','jaqueta','terno','colete','mascara','oculos','visao_noturna','bone','capacete','pistola','fuzil','cabelo_curto')
BICHO=('cabecas_de_tras','cabeca_da_frente','tres_cabecas','duas_cabecas','coleira','chamas','costelas','dentes','juba','espinhos','sela')
pecas=[]
for k,s in S.items():
    if s['encaixe'] and not s['pontos'] and not s.get('ancora'):
        us=''.join(s['L']); m=sorted({v['mat'] for c,v in s['cores'].items() if c in us and v['tom'] not in('contorno','olho','brilho')})
        pecas.append(f'- {k}: {DESC[k]}. Partes para pintar: {", ".join(m)}.')
t=open('fonte/cole-na-ia.txt').read().replace('{{ROUPAS}}','De hoje: '+', '.join(HOJE[1:]+NEUTRA)+'.\n   Antigas, só se o pedido for de fantasia ou época antiga: '+', '.join(k for k in B['U'] if k not in BICHO+HOJE+NEUTRA)+'.').replace('{{ROUPAS_BICHO}}',', '.join(k for k in B['U'] if k in BICHO)).replace('{{PECAS}}','\n'.join(pecas)).replace('{{CORES}}',', '.join(o.NOMES)).replace('{{HEROI}}',linhas('heroi',1)).replace('{{POCAO}}',open('.claude/skills/pixel-art-estudio/bases/pocao.txt').read().strip()).replace('{{LETRAS}}',o.PADRAO)
assert '{{' not in t
open('COLE-NA-IA.txt','w').write(t); open('.claude/skills/pixel-art-estudio/guia/MANUAL.txt','w').write(t)

def q(x): return json.dumps(x,ensure_ascii=False).replace('</','<\\/')
bt='\n'.join(open('.claude/skills/pixel-art-estudio/bases/'+f).read() for f in sorted(os.listdir('.claude/skills/pixel-art-estudio/bases')))
h=open('fonte/pagina.html').read().replace('/*NUCLEO*/',open('fonte/nucleo.js').read()).replace('/*DADOS*/','const BASES_TXT = '+q(bt)+';\nconst REGRAS = '+q(t)+';\nconst PRONTOS = '+q(json.load(open('fonte/estilos.json')))+';')
open('oficina.html','w').write(h)
print(len(t),'letras no prompt;',len(h),'na pagina')
