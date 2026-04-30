// WebinarHub – Main JS (Clean & Static)
document.addEventListener('DOMContentLoaded', () => {

  // ── Navbar scroll effect ──────────────────────────
  const nav = document.getElementById('mainNav');
  if (nav) {
    window.addEventListener('scroll', () => {
      nav.style.boxShadow = window.scrollY > 50
        ? '0 4px 32px rgba(0,0,0,0.1)'
        : 'none';
    });
  }

  // ── Auto-dismiss alerts after 4 seconds ───────────
  document.querySelectorAll('.alert').forEach(alert => {
    setTimeout(() => {
      if (typeof bootstrap !== 'undefined' && bootstrap.Alert) {
        const bsAlert = new bootstrap.Alert(alert);
        bsAlert.close();
      } else {
        alert.remove();
      }
    }, 4000);
  });

  // ── Seats progress bars (Instant) ─────────────────
  function initSeatsBars() {
    document.querySelectorAll('[data-seats]').forEach(wrap => {
      const total  = parseInt(wrap.dataset.seats  || 0);
      const filled = parseInt(wrap.dataset.filled || 0);
      const bar    = wrap.querySelector('.seats-fill');
      if (bar && total > 0) {
        const pct = Math.min(100, Math.round((filled / total) * 100));
        bar.style.width = pct + '%';
        bar.style.background = pct >= 90
          ? 'linear-gradient(90deg,#ff6b6b,#ff9a9a)'
          : 'linear-gradient(90deg,#6c63ff,#00d4aa)';
      }
    });
  }
  initSeatsBars();

  // ── Event type visual badge color ─────────────────
  document.querySelectorAll('[data-event-type]').forEach(el => {
    el.className += el.dataset.eventType === 'workshop' ? ' badge-workshop' : ' badge-webinar';
  });

  // ── Countdown timer for upcoming events ───────────
  document.querySelectorAll('[data-countdown]').forEach(el => {
    const target = new Date(el.dataset.countdown).getTime();
    const update = () => {
      const now  = Date.now();
      const diff = target - now;
      if (diff <= 0) { el.textContent = 'Happening Now!'; return; }
      const d = Math.floor(diff / 86400000);
      const h = Math.floor((diff % 86400000) / 3600000);
      const m = Math.floor((diff % 3600000)  / 60000);
      el.textContent = `${d}d ${h}h ${m}m`;
    };
    update();
    setInterval(update, 60000);
  });

});
