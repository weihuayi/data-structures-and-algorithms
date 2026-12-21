/* Local stable-page links for homework; use the common navigation control. */
document.addEventListener('click', (e)=>{
  const link=e.target.closest('a[data-d24-jump]');
  if(!link || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
  const slides=Array.from(document.querySelectorAll('main .slide'));
  const i=slides.findIndex(s=>s.dataset.pageId===link.dataset.d24Jump);
  const select=document.querySelector('#slide-select');
  if(i<0||!select) return;
  e.preventDefault(); select.value=String(i); select.dispatchEvent(new Event('change',{bubbles:true}));
});
