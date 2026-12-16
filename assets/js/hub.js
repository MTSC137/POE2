document.addEventListener('DOMContentLoaded', () => {
  // 1. Live Search & Category Filtering
  const searchInput = document.getElementById('guideSearch');
  const filterBtns = document.querySelectorAll('#filterPills .pill-btn');
  const cards = document.querySelectorAll('.guide-card');
  const buildSection = document.getElementById('section-builds');
  const systemSection = document.getElementById('section-systems');
  const buildCountEl = document.getElementById('buildCount');
  const systemCountEl = document.getElementById('systemCount');
  const emptyState = document.getElementById('emptyState');

  let activeFilter = 'all';

  function applyFilters() {
    const query = searchInput.value.trim().toLowerCase();
    let visibleBuilds = 0;
    let visibleSystems = 0;

    cards.forEach(card => {
      const tags = (card.dataset.tags || '').toLowerCase();
      const group = card.dataset.group || '';
      const text = card.textContent.toLowerCase();

      const matchFilter = activeFilter === 'all' || tags.includes(activeFilter);
      const matchQuery = !query || text.includes(query) || tags.includes(query);
      const show = matchFilter && matchQuery;

      card.style.display = show ? 'flex' : 'none';
      if (show) {
        if (group === 'build') visibleBuilds++;
        if (group === 'system') visibleSystems++;
      }
    });

    buildSection.style.display = visibleBuilds > 0 ? 'block' : 'none';
    systemSection.style.display = visibleSystems > 0 ? 'block' : 'none';
    buildCountEl.textContent = `${visibleBuilds} Guides`;
    systemCountEl.textContent = `${visibleSystems} Guides`;

    emptyState.style.display = (visibleBuilds + visibleSystems === 0) ? 'block' : 'none';
  }

  searchInput.addEventListener('input', applyFilters);

  filterBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      filterBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeFilter = btn.dataset.filter;
      applyFilters();
    });
  });

  // Keyboard shortcut "/" to focus search
  document.addEventListener('keydown', (e) => {
    if (e.key === '/' && document.activeElement !== searchInput) {
      e.preventDefault();
      searchInput.focus();
    }
  });

  // 2. Subtle Wraeclast Ember Particles Background
  const canvas = document.getElementById('emberCanvas');
  if (canvas && canvas.getContext) {
    const ctx = canvas.getContext('2d');
    let width = (canvas.width = window.innerWidth);
    let height = (canvas.height = window.innerHeight);

    const colors = ['rgba(212, 168, 83, ', 'rgba(225, 45, 57, ', 'rgba(168, 85, 247, '];
    const particles = Array.from({ length: 38 }, () => ({
      x: Math.random() * width,
      y: Math.random() * height,
      r: Math.random() * 1.8 + 0.6,
      vx: (Math.random() - 0.5) * 0.25,
      vy: -(Math.random() * 0.35 + 0.12),
      alpha: Math.random() * 0.55 + 0.15,
      color: colors[Math.floor(Math.random() * colors.length)]
    }));

    window.addEventListener('resize', () => {
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    });

    function animate() {
      ctx.clearRect(0, 0, width, height);
      for (const p of particles) {
        p.x += p.vx;
        p.y += p.vy;
        if (p.y < -10) {
          p.y = height + 10;
          p.x = Math.random() * width;
        }
        if (p.x < -10) p.x = width + 10;
        if (p.x > width + 10) p.x = -10;

        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fillStyle = `${p.color}${p.alpha})`;
        ctx.fill();
      }
      requestAnimationFrame(animate);
    }
    animate();
  }
});
