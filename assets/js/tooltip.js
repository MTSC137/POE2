(function() {
  // Icons are served locally from assets/icons/ (Fextralife wiki PNGs); no remote fallback needed.

  // Hover / Tap Message Popup Tooltip
  const tip = document.createElement('div');
  tip.className = 'poe-tooltip';
  tip.setAttribute('role', 'tooltip');
  tip.innerHTML = `
    <div class="poe-tip-head">
      <img class="poe-tip-icon" src="" alt="" width="36" height="36">
      <div class="poe-tip-titles">
        <div class="poe-tip-name"></div>
        <div class="poe-tip-type"></div>
      </div>
    </div>
    <div class="poe-tip-desc"></div>
    <div class="poe-tip-req"><div class="poe-tip-req-title">เงื่อนไข / เลเวล</div><ul></ul></div>
  `;
  document.body.appendChild(tip);

  const iconEl = tip.querySelector('.poe-tip-icon');
  const nameEl = tip.querySelector('.poe-tip-name');
  const typeEl = tip.querySelector('.poe-tip-type');
  const descEl = tip.querySelector('.poe-tip-desc');
  const reqEl = tip.querySelector('.poe-tip-req');
  const reqList = reqEl.querySelector('ul');
  let activeTarget = null;

  function showTip(el, clientX, clientY) {
    const title = el.dataset.tipTitle;
    const desc = el.dataset.tipDesc;
    if (!title || !desc) return;

    const type = el.dataset.tipType || '';
    const innerImg = el.querySelector('img');
    const icon = innerImg ? (innerImg.currentSrc || innerImg.src) : (el.dataset.tipIcon || '');

    nameEl.textContent = title;
    typeEl.textContent = type;
    typeEl.style.display = type ? 'block' : 'none';
    descEl.textContent = desc;

    // Optional requirements: data-tip-req="line 1|line 2|..."
    const req = (el.dataset.tipReq || '').split('|').map(t => t.trim()).filter(Boolean);
    reqList.replaceChildren(...req.map(t => { const li = document.createElement('li'); li.textContent = t; return li; }));
    reqEl.style.display = req.length ? 'block' : 'none';

    if (icon) {
      iconEl.src = icon;
      iconEl.style.display = 'block';
    } else {
      iconEl.style.display = 'none';
    }

    tip.classList.add('visible');
    positionTip(clientX, clientY);
  }

  function positionTip(x, y) {
    const pad = 14;
    const rect = tip.getBoundingClientRect();
    let left = x + 16;
    let top = y + 16;
    if (left + rect.width + pad > window.innerWidth) left = Math.max(pad, x - rect.width - 16);
    if (top + rect.height + pad > window.innerHeight) top = Math.max(pad, y - rect.height - 16);
    tip.style.left = left + 'px';
    tip.style.top = top + 'px';
  }

  function hideTip() {
    tip.classList.remove('visible');
    activeTarget = null;
  }

  document.addEventListener('mouseover', (e) => {
    const el = e.target.closest('[data-tip-title]');
    if (!el) return;
    activeTarget = el;
    showTip(el, e.clientX, e.clientY);
  });
  document.addEventListener('mousemove', (e) => {
    if (activeTarget) positionTip(e.clientX, e.clientY);
  });
  document.addEventListener('mouseout', (e) => {
    const el = e.target.closest('[data-tip-title]');
    if (!el) return;
    if (!e.relatedTarget || !el.contains(e.relatedTarget)) hideTip();
  });
  document.addEventListener('click', (e) => {
    const el = e.target.closest('[data-tip-title]');
    if (el && !el.matches('a[href]')) {
      const r = el.getBoundingClientRect();
      showTip(el, r.left + r.width / 2, r.bottom);
    } else if (!e.target.closest('.poe-tooltip')) {
      hideTip();
    }
  });
  window.addEventListener('scroll', hideTip, { passive: true });
})();
