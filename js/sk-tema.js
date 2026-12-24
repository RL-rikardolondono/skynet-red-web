
/* v108: el usuario escoge fondo claro (de fábrica, 21 dic 2026) u oscuro; el claro apaga el tema oscuro tipo vidrio */
function skTemaAct(){try{return localStorage.getItem('skTema')||'claro'}catch(e){return 'claro'}}
function skTemaAplicar(){const cl=skTemaAct()==='claro';['tema-oscuro','tema-oscuro-arreglo'].forEach(id=>{const e=document.getElementById(id);if(e)e.disabled=cl});document.documentElement.classList.toggle('skClaro',cl);const m=document.querySelector('meta[name=theme-color]');if(m)m.setAttribute('content',cl?'#ffffff':'#040D1A')}
function skTema(v){try{localStorage.setItem('skTema',v)}catch(e){}skTemaAplicar();if(typeof render==='function')render();if(typeof toast==='function')toast(v==='claro'?'Fondo claro activado.':'Fondo oscuro activado.')}
skTemaAplicar();document.addEventListener('DOMContentLoaded',skTemaAplicar);
