(function(){var r=document.documentElement,b=document.getElementById('theme'),m=document.getElementById('menu'),n=document.getElementById('mobile-nav');
function dark(){return r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches}
function label(){b.textContent=dark()?'Light':'Dark'}label();
b.onclick=function(){r.dataset.theme=dark()?'light':'dark';try{localStorage.setItem('theme',r.dataset.theme)}catch(e){}label()};
m.onclick=function(){var o=n.classList.toggle('open');m.setAttribute('aria-expanded',o)}})();

document.querySelectorAll('.video-facade').forEach(function(btn){btn.onclick=function(){var id=btn.getAttribute('data-video'),title=btn.getAttribute('data-title')||'Robot video',frame=document.createElement('div');frame.className='video-frame';frame.innerHTML='<iframe src="https://www.youtube-nocookie.com/embed/'+id+'?autoplay=0" title="'+title.replace(/"/g,'')+'" allow="encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>';btn.replaceWith(frame)}});

(function(){var f=document.getElementById('signup');if(!f)return;var m=f.querySelector('.su-msg'),b=f.querySelector('button');
f.onsubmit=function(ev){ev.preventDefault();b.disabled=true;m.textContent='Sending...';
fetch('https://needrix.com/api/public/newsletter/subscribe',{method:'POST',credentials:'omit',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:f.email.value,consent:f.consent.checked,website:f.website.value})})
.then(function(r){return r.json().then(function(v){m.textContent=v.message||v.error||'Please try again.';b.disabled=r.ok;if(r.ok)f.email.value=''})})
.catch(function(){m.textContent='That did not go through. Please try again.';b.disabled=false})}})();
