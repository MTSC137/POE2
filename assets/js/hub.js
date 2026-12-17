document.addEventListener('DOMContentLoaded', () => {
  const searchInput = document.getElementById('guideSearch');
  const filterBtns = document.querySelectorAll('#filterPills .pill-btn');
  const cards = document.querySelectorAll('.guide-card');
  const buildSec = document.getElementById('section-builds');
  const sysSec = document.getElementById('section-systems');
  const buildCount = document.getElementById('buildCount');
  const sysCount = document.getElementById('systemCount');
  const emptyState = document.getElementById('emptyState');
  let activeFilter = 'all';

  function applyFilters() {
    const q = searchInput.value.trim().toLowerCase();
    let b = 0, s = 0;
    cards.forEach(card => {
      const tags = (card.dataset.tags || '').toLowerCase();
      const group = card.dataset.group || '';
      const show = (activeFilter === 'all' || tags.includes(activeFilter)) && (!q || card.textContent.toLowerCase().includes(q) || tags.includes(q));
      card.style.display = show ? 'flex' : 'none';
      if (show) { if (group === 'build') b++; else s++; }
    });
    buildSec.style.display = b ? 'block' : 'none';
    sysSec.style.display = s ? 'block' : 'none';
    buildCount.textContent = `${b} Guides`;
    sysCount.textContent = `${s} Guides`;
    emptyState.style.display = (b + s === 0) ? 'block' : 'none';
  }

  searchInput.addEventListener('input', applyFilters);
  filterBtns.forEach(btn => btn.addEventListener('click', () => {
    filterBtns.forEach(x => x.classList.remove('active'));
    btn.classList.add('active');
    activeFilter = btn.dataset.filter;
    applyFilters();
  }));

  document.addEventListener('keydown', e => {
    if (e.key === '/' && document.activeElement !== searchInput) { e.preventDefault(); searchInput.focus(); }
  });

  // Subtle ember particles
  const canvas = document.getElementById('emberCanvas');
  if (canvas && canvas.getContext) {
    const ctx = canvas.getContext('2d');
    let w = (canvas.width = window.innerWidth), h = (canvas.height = window.innerHeight);
    const cols = ['rgba(212,168,83,', 'rgba(225,45,57,', 'rgba(168,85,247,'];
    const pts = Array.from({ length: 30 }, () => ({
      x: Math.random() * w, y: Math.random() * h, r: Math.random() * 1.6 + 0.6,
      vx: (Math.random() - 0.5) * 0.22, vy: -(Math.random() * 0.3 + 0.1),
      a: Math.random() * 0.5 + 0.15, c: cols[Math.floor(Math.random() * cols.length)]
    }));
    window.addEventListener('resize', () => { w = canvas.width = window.innerWidth; h = canvas.height = window.innerHeight; });
    (function loop() {
      ctx.clearRect(0, 0, w, h);
      for (const p of pts) {
        p.x += p.vx; p.y += p.vy;
        if (p.y < -10) { p.y = h + 10; p.x = Math.random() * w; }
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fillStyle = `${p.c}${p.a})`; ctx.fill();
      }
      requestAnimationFrame(loop);
    })();
  }
});
