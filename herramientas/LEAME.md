# SkyFanz con seguridad estricta (v114, 24 dic 2026)

La página ya no tiene código JavaScript dentro del HTML. La política de seguridad (CSP) es `script-src 'self'`: ningún script en línea ni `eval`.

## Dónde está el código
- `js/sk-app.js`: la app completa. Antes estaba dentro de `index.html`.
- `js/sk-espejo.js`, `js/sk-config.js`, `js/sk-sw.js` y `js/sk-tema.js`: los bloques pequeños.
- `js/sk-h.js`: el registro de acciones. Se carga primero. Es un archivo **generado**: no se edita a mano.

## Cómo funcionan los botones
- Los textos HTML de la app pueden seguir escribiendo `onclick="algo()"`, como siempre. Cuando se asigna `innerHTML`, `outerHTML` o `insertAdjacentHTML`, `sk-h.js` renombra ese atributo a `data-onclick`.
- Un solo escuchador por tipo de evento busca el texto de la acción en el registro y ejecuta la función que corresponde. Nunca evalúa texto.
- Si una acción no está registrada, se usa un respaldo seguro. Ese respaldo solo acepta llamadas simples con valores fijos, por ejemplo `verPerfil('abc')` o `cerrarModal();ir('inicio')`. Para todo lo demás escribe en la consola: «acción sin registrar».
- En el código, los selectores deben usar `[data-onclick]` y `getAttribute('data-onclick')`.

## Después de editar `js/sk-app.js` (o `index.html`, `vinculo.js`)
Si agregó botones con código nuevo en `onclick`, rehaga el registro:

```
cd herramientas && npm i acorn && NODE_PATH=./node_modules python3 generar.py 114
```

Luego cambie `?v=` en `index.html` (y en `404.html`, que es una copia idéntica) y suba `CACHE` en `sw.js`.

Para probar en el navegador, con la sesión abierta: `__skCheck()` debe devolver `[]`.
