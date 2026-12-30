(function(){var r=document.documentElement,b=document.getElementById('theme'),m=document.getElementById('menu'),n=document.getElementById('mobile-nav');
function dark(){return r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches}
function label(){b.textContent=dark()?'Light':'Dark'}label();
b.onclick=function(){r.dataset.theme=dark()?'light':'dark';try{localStorage.setItem('theme',r.dataset.theme)}catch(e){}label()};
m.onclick=function(){var o=n.classList.toggle('open');m.setAttribute('aria-expanded',o)}})();
