/* Native popovers open/close without scripting. Retire stale overlays when
 * shared navigation changes the active slide (including keyboard navigation). */
(() => {
  const slide = document.querySelector('[data-page-id="choose-method"]');
  if (!slide) return;
  const close = () => slide.querySelectorAll('[data-knowledge-popup]:popover-open').forEach(panel => panel.hidePopover());
  new MutationObserver(() => { if (!slide.classList.contains('active')) close(); })
    .observe(slide, {attributes:true, attributeFilter:['class']});
  document.getElementById('read')?.addEventListener('click', close);
})();
