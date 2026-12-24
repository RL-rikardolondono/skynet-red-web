#!/usr/bin/env python3
"""Extrae las plantillas de manejadores en línea (onclick="...") del HTML y de los
textos de JavaScript, y genera el registro de funciones para la CSP estricta."""
import re, sys, json, html

TIPOS = r'(click|change|input|keydown|keyup|keypress|loadedmetadata|timeupdate|contextmenu|dblclick|pointerdown|pointerup|pointerleave|pointerenter|ended|submit|load|error|focus|blur|scroll|mouseover|mouseout|mouseenter|mouseleave|touchstart|touchend|play|pause|wheel)'

def js_unescape(t):
    out = []; i = 0
    while i < len(t):
        c = t[i]
        if c == '\\' and i + 1 < len(t):
            n = t[i+1]
            if n == 'n': out.append('\n')
            elif n == 't': out.append('\t')
            elif n == 'u' and re.match(r'[0-9a-fA-F]{4}', t[i+2:i+6]):
                out.append(chr(int(t[i+2:i+6], 16))); i += 6; continue
            else: out.append(n)
            i += 2; continue
        out.append(c); i += 1
    return ''.join(out)

def leer_expr(s, i):
    """Lee una expresión JS desde i hasta un '+' de nivel 0 seguido de comilla simple."""
    prof = 0; j = i
    while j < len(s):
        c = s[j]
        if c in '([{': prof += 1
        elif c in ')]}': prof -= 1
        elif c in '\'"`':
            q = c; j += 1
            while j < len(s) and s[j] != q:
                if s[j] == '\\': j += 1
                j += 1
        elif c == '+' and prof == 0:
            k = j + 1
            while k < len(s) and s[k] in ' \n\t': k += 1
            if k < len(s) and s[k] == "'":
                return s[i:j].strip(), k + 1
        if prof < 0: return None, None
        j += 1
    return None, None

def plantilla_js(s, i):
    """i = posición justo después de  on<tipo>="  dentro de un texto JS con comilla simple.
    Devuelve lista de partes: ('L', texto) o ('P', expresión)."""
    partes = []; lit = []; j = i
    while j < len(s):
        c = s[j]
        if c == '\\':
            lit.append(s[j:j+2]); j += 2; continue
        if c == '"':
            partes.append(('L', ''.join(lit))); return partes
        if c == "'":
            partes.append(('L', ''.join(lit))); lit = []
            k = j + 1
            while k < len(s) and s[k] in ' \n\t': k += 1
            if k >= len(s) or s[k] != '+': return None
            e, nj = leer_expr(s, k + 1)
            if e is None: return None
            partes.append(('P', e)); j = nj; continue
        if c == '\n': return None
        lit.append(c); j += 1
    return None

def literales_de(expr):
    """Textos entre comillas simples dentro de una expresión (para variantes de código)."""
    return [js_unescape(m) for m in re.findall(r"'((?:[^'\\]|\\.)*)'", expr)]

def procesar(fuentes):
    exactos = {}; plantillas = {}; raras = []
    for nombre, s, es_js in fuentes:
        for m in re.finditer(r'(?<![\w-])on' + TIPOS + r'="', s):
            ini = m.end()
            if not es_js:
                fin = s.find('"', ini); cod = html.unescape(s[ini:fin])
                exactos.setdefault(cod, nombre); continue
            partes = plantilla_js(s, ini)
            if partes is None:
                raras.append((nombre, s[m.start():m.start()+160])); continue
            partes = [(k, html.unescape(js_unescape(v)) if k == 'L' else v) for k, v in partes]
            if len(partes) == 1:
                exactos.setdefault(partes[0][1], nombre); continue
            plantillas.setdefault(json.dumps(partes, ensure_ascii=False), nombre)
    return exactos, plantillas, raras

if __name__ == '__main__':
    fuentes = []
    for f in sys.argv[1:]:
        s = open(f, encoding='utf-8').read()
        if f.endswith('.js'):
            fuentes.append((f, s, True))
        else:
            # separa HTML de los bloques <script>
            pos = 0
            for m in re.finditer(r'<script([^>]*)>(.*?)</script>', s, re.S):
                fuentes.append((f + ':html', s[pos:m.start()], False))
                if 'ld+json' not in m.group(1): fuentes.append((f + ':js', m.group(2), True))
                pos = m.end()
            fuentes.append((f + ':html', s[pos:], False))
    ex, pl, ra = procesar(fuentes)
    json.dump({'exactos': ex, 'plantillas': list(pl.keys()), 'raras': ra}, open('/tmp/plantillas.json', 'w'), ensure_ascii=False, indent=0)
    print('exactos', len(ex), 'plantillas', len(pl), 'raras', len(ra))
