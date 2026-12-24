/* SkyFanz · acciones de los botones sin código en línea (política de seguridad estricta).
   Los botones llevan data-onclick="..." (antes onclick). Aquí cada texto de acción
   corresponde a una función ya escrita; nunca se evalúa texto. Generado: __FECHA__ */
(function(){
'use strict';
var F=__FUNCS__;
var E=__EXACTOS__;
var T=__PLANTILLAS__;
function R(n){switch(n){__RESOLVER__}return window[n]}
var TIPOS=/(\s)on(__TIPOS__)\s*=/gi;
var TAG=/<[a-zA-Z][^\s>\/]*(?:\s+[^\s=>\/]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+))?)*\s*\/?>/g;
function rw(h){if(typeof h!=='string'||h.indexOf('on')<0)return h;return h.replace(TAG,function(t){return t.indexOf('on')<0?t:t.replace(TIPOS,'$1data-on$2=')})}
window.__skRw=rw;
['innerHTML','outerHTML'].forEach(function(p){var d=Object.getOwnPropertyDescriptor(Element.prototype,p);if(!d||!d.set)return;
 Object.defineProperty(Element.prototype,p,{configurable:true,enumerable:d.enumerable,get:d.get,set:function(v){d.set.call(this,rw(v))}})});
(function(){var d=window.ShadowRoot&&Object.getOwnPropertyDescriptor(ShadowRoot.prototype,'innerHTML');if(d&&d.set)Object.defineProperty(ShadowRoot.prototype,'innerHTML',{configurable:true,get:d.get,set:function(v){d.set.call(this,rw(v))}})})();
var iah=Element.prototype.insertAdjacentHTML;Element.prototype.insertAdjacentHTML=function(w,h){return iah.call(this,w,rw(h))};
var sa=Element.prototype.setAttribute;Element.prototype.setAttribute=function(n,v){if(typeof n==='string'&&/^on[a-z]+$/i.test(n))n='data-'+n.toLowerCase();return sa.call(this,n,v)};
function des(v){return String(v).replace(/\\(u[0-9a-fA-F]{4}|.)/g,function(m,c){return c.length>1?String.fromCharCode(parseInt(c.slice(1),16)):c==='n'?'\n':c==='t'?'\t':c})}
function lit(v){var t=String(v).trim();if(/^-?\d+(\.\d+)?(e[+-]?\d+)?$/i.test(t))return +t;if(t==='true')return true;if(t==='false')return false;if(t==='null')return null;if(t==='undefined')return undefined;return t}
var cache=new Map();
function buscar(c){
 if(cache.has(c))return cache.get(c);var r=null;
 if(Object.prototype.hasOwnProperty.call(E,c))r=[E[c],[]];
 else for(var i=0;i<T.length;i++){var t=T[i];if(c.lastIndexOf(t[0],0)!==0)continue;if(!t[3])t[3]=new RegExp(t[1]);var m=t[3].exec(c);if(!m)continue;
  var a=[];for(var k=0;k<t[2].length;k++){var v=m[k+1];a.push(t[2][k]==='q'?des(v):t[2][k]==='u'?lit(v):v)}r=[t[4],a];break}
 if(!r){var f=mini(c);if(f)r=[-1,f]}
 if(cache.size>4000)cache.clear();cache.set(c,r);return r}
/* Respaldo seguro para acciones armadas con datos (p. ej. verPerfil('abc')): solo llamadas
   simples con valores fijos; nada se evalúa como código. */
function arg(s,el,ev){s=s.trim();var m;
 if((m=/^'((?:[^'\\]|\\.)*)'$/.exec(s))||(m=/^"((?:[^"\\]|\\.)*)"$/.exec(s)))return {v:des(m[1])};
 if(/^(-?\d+(\.\d+)?|true|false|null|undefined)$/.test(s))return {v:lit(s)};
 if(s==='this')return {v:el};if(s==='event')return {v:ev};
 if(/^[A-Za-z_$][\w$]*(\.[A-Za-z_$][\w$]*)*$/.test(s)){var p=s.split('.'),o=R(p[0]);for(var i=1;i<p.length;i++){if(o==null)return {v:undefined};o=o[p[i]]}return {v:o}}
 return null}
function partir(s,sep){var out=[],q=null,d=0,b=0;for(var i=0;i<s.length;i++){var c=s[i];if(q){if(c==='\\'){i++;continue}if(c===q)q=null;continue}
 if(c==="'"||c==='"'){q=c;continue}if(c==='('||c==='['||c==='{')d++;else if(c===')'||c===']'||c==='}')d--;else if(c===sep&&d===0){out.push(s.slice(b,i));b=i+1}}out.push(s.slice(b));return out}
function mini(c){var st=partir(c,';').map(function(x){return x.trim()}).filter(Boolean);if(!st.length)return null;
 for(var i=0;i<st.length;i++)if(!/^[A-Za-z_$][\w$]*(\.[A-Za-z_$][\w$]*)*\s*\(([\s\S]*)\)$/.test(st[i])&&!/^[A-Za-z_$][\w$]*(\.[A-Za-z_$][\w$]*)*\s*=\s*[^=][\s\S]*$/.test(st[i]))return null;
 return st}
function correrMini(st,el,ev){for(var i=0;i<st.length;i++){var s=st[i],m=/^([A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*)\s*\(([\s\S]*)\)$/.exec(s);
 if(m){var p=m[1].split('.'),o=null,f=R(p[0]);for(var k=1;k<p.length;k++){o=f;f=f==null?undefined:f[p[k]]}
  if(typeof f!=='function'){console.warn('[SkyFanz] acción desconocida:',s);return}
  var as=m[2].trim()?partir(m[2],','):[],vs=[];for(var j=0;j<as.length;j++){var a=arg(as[j],el,ev);if(!a){console.warn('[SkyFanz] acción no permitida:',s);return}vs.push(a.v)}
  f.apply(o,vs);continue}
 m=/^([A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)+)\s*=\s*([\s\S]+)$/.exec(s);
 if(m){var a2=arg(m[2],el,ev);if(!a2){console.warn('[SkyFanz] acción no permitida:',s);return}var pp=m[1].split('.'),ob=R(pp[0]);for(var z=1;z<pp.length-1;z++)ob=ob&&ob[pp[z]];if(ob)ob[pp[pp.length-1]]=a2.v;continue}
 console.warn('[SkyFanz] acción no permitida:',s);return}}
function correr(c,el,ev){var r=buscar(c);if(!r){console.warn('[SkyFanz] acción sin registrar:',c);return}
 if(r[0]===-1)return correrMini(r[1],el,ev);var v=F[r[0]].call(el,ev,r[1]);if(v===false&&ev&&ev.preventDefault)ev.preventDefault();return v}
window.__skRun=function(c){return correr(String(c||''),null,null)};
window.__skCheck=function(){var n={},faltan=[];document.querySelectorAll('*').forEach(function(el){for(var i=0;i<el.attributes.length;i++){var a=el.attributes[i];if(a.name.indexOf('data-on')===0&&!n[a.value]){n[a.value]=1;if(!buscar(a.value))faltan.push(a.value)}}});return faltan};
var NOB={__NOB__};
'__TODOS__'.split(',').forEach(function(t){var at='data-on'+t;
 document.addEventListener(t,function(ev){var n=ev.target;if(n&&n.nodeType!==1)n=n.parentElement;
  if(NOB[t]){if(n&&n.hasAttribute&&n.hasAttribute(at))correr(n.getAttribute(at),n,ev);return}
  while(n&&n.nodeType===1){if(n.hasAttribute(at)){try{correr(n.getAttribute(at),n,ev)}catch(e){console.error(e)}if(ev.cancelBubble)break}n=n.parentElement}},true)});
})();
