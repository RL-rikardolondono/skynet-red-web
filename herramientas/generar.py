#!/usr/bin/env python3
"""Convierte SkyFanz a CSP estricta: saca los <script> en línea a archivos, cambia on*="..."
por data-on*="..." y genera js/sk-h.js con una función por cada acción."""
import re, json, html, subprocess, sys, os, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extraer import procesar, js_unescape, TIPOS

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VER = sys.argv[1] if len(sys.argv) > 1 else '114'
src = subprocess.run(['git', '-C', REPO, 'show', 'HEAD:index.html'], capture_output=True, text=True).stdout
SOLO_REGISTRO = 'unsafe-inline' not in src
if SOLO_REGISTRO:
    # Ya convertido: se vuelve a armar el registro desde index.html y js/*.js (tras editar la app)
    src = open(REPO + '/index.html', encoding='utf-8').read()
    for n in ['sk-espejo', 'sk-config', 'sk-app', 'sk-sw', 'sk-tema']:
        src = src.replace('<script src="/js/%s.js' % n, '<script data-x="%s"></script><script src="/js/%s.js' % (n, n))
    def _inl(m):
        return '<script>' + open(REPO + '/js/%s.js' % m.group(1), encoding='utf-8').read() + '</script>'
    src = re.sub(r'<script data-x="([\w-]+)"></script><script src="/js/[\w-]+\.js\?v=\d+"></script>', _inl, src)
    src = re.sub(r'(?<![\w-])data-on(\w+)=', r'on\1=', src)
extra_js = {f: open(os.path.join(REPO, f), encoding='utf-8').read() for f in ['vinculo.js', 'salida-doble.js', 'silueta.js']}

# ---------- 1. bloques ----------
bloques = []  # (ini, fin, atributos, contenido)
for m in re.finditer(r'<script([^>]*)>(.*?)</script>', src, re.S):
    bloques.append((m.start(), m.end(), m.group(1), m.group(2)))
html_partes = []; pos = 0
for b in bloques:
    html_partes.append(src[pos:b[0]]); pos = b[1]
html_partes.append(src[pos:])

def para_parsear(js):
    # la expresión .replace(/'/g,...) confunde al lector de comillas: se cambia solo para leer
    return js.replace(".replace(/'/g,", ".replace(RXQ,")

fuentes = [('html', p, False) for p in html_partes]
for b in bloques:
    if 'src=' not in b[2] and 'ld+json' not in b[2]:
        fuentes.append(('js', para_parsear(b[3]), True))
for f, s in extra_js.items():
    fuentes.append((f, para_parsear(s), True))
exactos, plantillas, raras = procesar(fuentes)
for r in raras: print('RARA', r[1][:110].replace('\n', ' '))

# ---------- 2. variantes de las acciones armadas con condiciones ----------
extra_ex = ['verPerfil(S.me)', 'nuevaHistoria()', 'publicar(null)', 'registro()', 'cerrarModal()', 'opcGuinos()',
            'playPagar()', 'prodPagar()']
extra_pl = [[['L', "verHistorias('"], ['P', 'x'], ['L', "')"]],
            [['L', "publicar('"], ['P', 'x'], ['L', "')"]],
            [['L', "comprarPack('"], ['P', 'x'], ['L', "')"]],
            [['L', "filtroN='"], ['P', 'x'], ['L', "';pintarPrev()"]]]
for c in extra_ex: exactos.setdefault(c, 'manual')
todas = [json.loads(p) for p in plantillas] + extra_pl

def estado_comillas(partes):
    q = None; info = []; prev = ''
    for k, v in partes:
        if k == 'L':
            i = 0
            while i < len(v):
                c = v[i]
                if q:
                    if c == '\\': i += 1
                    elif c == q: q = None
                elif c in '\'"`': q = c
                i += 1
            prev = v
        else:
            info.append(q if q else ('p' if prev.rstrip().endswith('.') else 'u'))
    return info

funcs = []; idx = {}
def func(body):
    if body not in idx:
        idx[body] = len(funcs); funcs.append(body)
    return idx[body]

E = {}; T = []; descartes = []
for c in exactos:
    E[c] = func(c)
for partes in todas:
    # partes vacías y solo-variable: se dejan al respaldo seguro
    if len(partes) == 3 and partes[0] == ['L', ''] and partes[2] == ['L', ''] or all(k == 'P' or v == '' for k, v in partes):
        continue
    info = estado_comillas(partes)
    body = ''; rx = '^'; kinds = []; n = 0
    for k, v in partes:
        if k == 'L':
            body += v; rx += re.escape(v)
        else:
            q = info[n]
            if q == 'p':
                body = body.rstrip()[:-1] + '[__a[%d]]' % n; kinds.append('p')
            elif q == 'u':
                body += '__a[%d]' % n; kinds.append('u')
            else:
                body += q + '+__a[%d]+' % n + q; kinds.append('q')
            rx += r'([\s\S]*?)'; n += 1
    rx += '$'
    lit0 = partes[0][1] if partes[0][0] == 'L' else ''
    T.append([lit0, rx, kinds, None, func(body), sum(len(v) for k, v in partes if k == 'L')])

# ---------- 3. revisar con node que cada función sea JavaScript válido ----------
json.dump(funcs, open('/tmp/funcs.json', 'w'))
chk = subprocess.run(['node', '-e', '''
const f=require('/tmp/funcs.json');const mal=[];
f.forEach((b,i)=>{try{new Function('event','__a',b)}catch(e){mal.push(i)}});
console.log(JSON.stringify(mal))'''], capture_output=True, text=True)
mal = set(json.loads(chk.stdout))
for i in sorted(mal): descartes.append(funcs[i])
E = {c: i for c, i in E.items() if i not in mal}
T = [t for t in T if t[4] not in mal]
T.sort(key=lambda t: -t[5])
for d in descartes: print('DESCARTADA', d[:120].replace('\n', ' '))

# ---------- 4. nombres globales (let/const) para el respaldo seguro ----------
app_js = '\n'.join(b[3] for b in bloques if 'src=' not in b[2] and 'ld+json' not in b[2])
open('/tmp/app.js', 'w').write(app_js)
nom = subprocess.run(['node', '-e', '''
const a=require('acorn');const s=require('fs').readFileSync('/tmp/app.js','utf8');
const t=a.parse(s,{ecmaVersion:'latest',sourceType:'script',allowReturnOutsideFunction:true});const n=new Set();
for(const x of t.body){if(x.type==='VariableDeclaration'&&x.kind!=='var')x.declarations.forEach(d=>{if(d.id.type==='Identifier')n.add(d.id.name)});
 if(x.type==='ClassDeclaration')n.add(x.id.name)}
console.log(JSON.stringify([...n]))'''], capture_output=True, text=True, env=dict(os.environ, NODE_PATH=os.environ.get('NODE_PATH', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'node_modules'))))
if nom.returncode: print(nom.stderr[:2000]); sys.exit(1)
nombres = json.loads(nom.stdout)
resolver = ''.join("case %s:return typeof %s==='undefined'?undefined:%s;" % (json.dumps(n), n, n) for n in nombres)

# ---------- 5. escribir js/sk-h.js ----------
tipos_todos = sorted(set(re.findall(r'(?<![\w-])on' + TIPOS + r'="', src + ''.join(extra_js.values()))))
nob = ['loadedmetadata', 'timeupdate', 'pointerleave', 'pointerenter', 'ended', 'load', 'error', 'focus', 'blur', 'mouseenter', 'mouseleave', 'scroll', 'play', 'pause']
rt = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'runtime.js'), encoding='utf-8').read()
fs = '[' + ',\n'.join('function(event,__a){' + ('' if i in mal else b) + '\n}' for i, b in enumerate(funcs)) + ']'
rt = (rt.replace('__FUNCS__', fs)
        .replace('__EXACTOS__', json.dumps(E, ensure_ascii=False))
        .replace('__PLANTILLAS__', json.dumps([t[:5] for t in T], ensure_ascii=False))
        .replace('__RESOLVER__', resolver)
        .replace('__TIPOS__', TIPOS.strip('()'))
        .replace('__NOB__', ','.join('%s:1' % t for t in nob))
        .replace('__TODOS__', ','.join(sorted(set(tipos_todos) | {'click'})))
        .replace('__FECHA__', datetime.date.today().isoformat()))
os.makedirs(REPO + '/js', exist_ok=True)
open(REPO + '/js/sk-h.js', 'w', encoding='utf-8').write(rt)

# ---------- 6. index.html con los scripts afuera ----------
nombres_js = iter(['sk-espejo', 'sk-config', 'sk-app', 'sk-sw', 'sk-tema', 'sk-extra1', 'sk-extra2'])
def parche_app(js):
    js = js.replace("'[onclick]'", "'[data-onclick]'").replace("getAttribute('onclick')", "getAttribute('data-onclick')")
    js = js.replace('[onclick^=', '[data-onclick^=')
    js = js.replace('try{new Function(p.acc)()}catch(e){console.error(e)}', 'try{window.__skRun(p.acc)}catch(e){console.error(e)}')
    assert 'new Function' not in js
    return js
def rw_html(h):
    TAG = re.compile(r'<[a-zA-Z][^\s>/]*(?:\s+[^\s=>/]+(?:\s*=\s*(?:"[^"]*"|\'[^\']*\'|[^\s>]+))?)*\s*/?>')
    return TAG.sub(lambda m: re.sub(r'(\s)on' + TIPOS + r'\s*=', r'\1data-on\2=', m.group(0)), h)
salida = []; pos = 0; archivos = {}
for b in bloques:
    salida.append(rw_html(src[pos:b[0]]))
    if 'src=' in b[2] or 'ld+json' in b[2]:
        tag = src[b[0]:b[1]].replace('src="salida-doble.js', 'src="/salida-doble.js')
        salida.append(tag)
    else:
        n = next(nombres_js); cuerpo = parche_app(b[3])
        archivos[n] = cuerpo
        salida.append('<script src="/js/%s.js?v=%s"></script>' % (n, VER))
    pos = b[1]
salida.append(rw_html(src[pos:]))
out = ''.join(salida)
out = out.replace('<script src="/silueta.js?v=1"></script>', '<script src="/js/sk-h.js?v=%s"></script>\n<script src="/silueta.js?v=1"></script>' % VER, 1)
out = out.replace("script-src 'self' 'unsafe-inline' 'unsafe-eval';", "script-src 'self';")
assert "script-src 'self';" in out
if SOLO_REGISTRO:
    print('registro rehecho: js/sk-h.js', len(funcs), 'funciones'); sys.exit(0)
for n, c in archivos.items():
    open('%s/js/%s.js' % (REPO, n), 'w', encoding='utf-8').write(c)
open(REPO + '/index.html', 'w', encoding='utf-8').write(out)
open(REPO + '/404.html', 'w', encoding='utf-8').write(out)
quedan = re.findall(r'(?<![\w-])on' + TIPOS + r'="', ''.join(rw_html(p) for p in html_partes))
print('funciones', len(funcs), 'exactas', len(E), 'plantillas', len(T), 'descartadas', len(descartes), 'archivos', list(archivos), 'atributos on* en HTML que quedan', len(quedan), 'nombres', len(nombres))
