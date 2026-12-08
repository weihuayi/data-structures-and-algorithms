/* D022 native popover precedent: retire support when navigation changes active slide or mode. */
(() => {
  const close = root => root.querySelectorAll('[data-knowledge-popup]:popover-open').forEach(panel => panel.hidePopover());
  for (const slide of document.querySelectorAll('.slide:has([data-knowledge-popup])')) {
    new MutationObserver(() => { if (!slide.classList.contains('active') && !document.body.classList.contains('reading')) close(slide); })
      .observe(slide,{attributes:true,attributeFilter:['class']});
  }
  for (const id of ['read','prev','next','slide-select']) {
    const el=document.getElementById(id);
    el?.addEventListener(id==='slide-select'?'change':'click',()=>close(document));
  }
  document.addEventListener('keydown',e=>{
    if (!/INPUT|SELECT|TEXTAREA/.test(e.target.tagName) && ['ArrowRight','ArrowLeft','PageUp','PageDown','Home','End'].includes(e.key)) close(document);
  });
})();
