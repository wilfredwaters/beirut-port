// Language: English (default) or Arabic.
// The choice comes from ?lang=ar or ?lang=en, else the last one picked, and is kept in localStorage.
// L('English text') gives the Arabic from i18n-ar.js when Arabic is on; text not in it stays English.
// {name} in a string is filled from the second argument: L('{n} km away', {n:38}).
// Switching language reloads the page, so the map, labels and chart are all built in the new one.
// Arabic turns the page right to left (dir=rtl); the map and the timeline stay left to right.
(function(){
'use strict';
var KEY = 'beirut-lang';
var q = new URLSearchParams(location.search).get('lang');
var stored = null;
try { stored = localStorage.getItem(KEY); } catch(e){}
var lang = q === 'ar' || q === 'en' ? q : stored === 'ar' ? 'ar' : 'en';
try { localStorage.setItem(KEY, lang); } catch(e){}
window.LANG = lang;
window.L = function(s, vars){
  var t = lang === 'ar' && window.AR && Object.prototype.hasOwnProperty.call(window.AR, s) ? window.AR[s] : s;
  return vars ? t.replace(/\{(\w+)\}/g, function(m, k){ return vars[k] != null ? vars[k] : m; }) : t;
};
// Numbers with Western digits in both, as Lebanese papers print them: 2,112.
window.LOCALE = lang === 'ar' ? 'ar-LB-u-nu-latn' : 'en-US';
window.setLang = function(to){
  try { localStorage.setItem(KEY, to); } catch(e){}
  var u = new URL(location.href);
  u.searchParams.set('lang', to);
  location.href = u.toString();
};
if(lang === 'ar'){ document.documentElement.lang = 'ar'; document.documentElement.dir = 'rtl'; }
// The page's fixed text: an element with data-l has its whole inner HTML looked up; any other text,
// and titles, aria-labels and alt text, are looked up as they stand.
window.translatePage = function(root){
  if(lang !== 'ar'){ return; }
  root = root || document.body;
  root.querySelectorAll('[data-l]').forEach(function(el){ el.innerHTML = L(el.innerHTML.trim()); });
  root.querySelectorAll('[title],[aria-label],[alt]').forEach(function(el){
    ['title', 'aria-label', 'alt'].forEach(function(a){ var v = el.getAttribute(a); if(v){ el.setAttribute(a, L(v)); } });
  });
  var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n, todo = [];
  while((n = w.nextNode())){ if(!n.parentElement.closest('[data-l],script,style')){ todo.push(n); } }
  todo.forEach(function(t){
    var s = t.nodeValue.trim();
    if(s && window.AR && Object.prototype.hasOwnProperty.call(window.AR, s)){ t.nodeValue = t.nodeValue.replace(s, window.AR[s]); }
  });
};
})();
