/**
 * WebinarHub — Antigravity-Style Particle System
 * Floating coloured dots that drift gently across the hero section
 */

(function () {
    const canvas = document.getElementById('particleCanvas');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    let W, H, particles = [], animId;

    // Palette — purple, teal, pink, blue, yellow (matches brand)
    const COLORS = [
        '#6c63ff', '#00d4aa', '#ff6b6b', '#4a90e2',
        '#ffc107', '#a78bfa', '#34d399', '#f472b6',
        '#60a5fa', '#fb923c'
    ];

    const PARTICLE_COUNT = 120; // similar density to Antigravity

    function resize() {
        const hero = document.getElementById('heroSection');
        W = canvas.width = hero ? hero.offsetWidth : window.innerWidth;
        H = canvas.height = hero ? hero.offsetHeight : window.innerHeight;
    }

    function randomBetween(a, b) {
        return a + Math.random() * (b - a);
    }

    function createParticle() {
        return {
            x: randomBetween(0, W),
            y: randomBetween(0, H),
            r: randomBetween(2, 6),
            color: COLORS[Math.floor(Math.random() * COLORS.length)],
            alpha: randomBetween(0.3, 0.85),
            vx: randomBetween(-0.4, 0.4),
            vy: randomBetween(-0.6, -0.1),  // drift upward gently
            wobble: randomBetween(0, Math.PI * 2),
            wobbleSpeed: randomBetween(0.01, 0.03),
            wobbleAmp: randomBetween(0.3, 1.2),
            // some particles are tiny dashes (like Antigravity)
            shape: Math.random() > 0.7 ? 'rect' : 'circle',
            w: randomBetween(4, 10),
            h: randomBetween(2, 5),
            angle: randomBetween(0, Math.PI * 2),
            spin: randomBetween(-0.02, 0.02),
        };
    }

    function initParticles() {
        particles = [];
        for (let i = 0; i < PARTICLE_COUNT; i++) {
            particles.push(createParticle());
        }
    }

    function drawParticle(p) {
        ctx.save();
        ctx.globalAlpha = p.alpha;
        ctx.fillStyle = p.color;
        ctx.translate(p.x, p.y);
        ctx.rotate(p.angle);

        if (p.shape === 'rect') {
            ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
        } else {
            ctx.beginPath();
            ctx.arc(0, 0, p.r, 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.restore();
    }

    function updateParticle(p) {
        p.wobble += p.wobbleSpeed;
        p.x += p.vx + Math.sin(p.wobble) * p.wobbleAmp;
        p.y += p.vy;
        p.angle += p.spin;

        // Fade out near top, reset at bottom
        if (p.y < -20) {
            p.y = H + 10;
            p.x = randomBetween(0, W);
        }
        if (p.x < -20) p.x = W + 10;
        if (p.x > W + 20) p.x = -10;
    }

    function animate() {
        ctx.clearRect(0, 0, W, H);
        particles.forEach(p => {
            updateParticle(p);
            drawParticle(p);
        });
        animId = requestAnimationFrame(animate);
    }

    // ── Counter animation (number count-up) ─────────────
    function animateCounters() {
        document.querySelectorAll('.counter').forEach(el => {
            const target = parseInt(el.dataset.target || 0, 10);
            if (!target) { el.textContent = '0'; return; }
            let current = 0;
            const step = Math.max(1, Math.floor(target / 60));
            const timer = setInterval(() => {
                current = Math.min(current + step, target);
                el.textContent = current;
                if (current >= target) clearInterval(timer);
            }, 25);
        });
    }

    // ── Typewriter cursor blink ──────────────────────────
    function initCursor() {
        const cursor = document.querySelector('.hero-cursor');
        if (!cursor) return;
        setInterval(() => {
            cursor.style.opacity = cursor.style.opacity === '0' ? '1' : '0';
        }, 530);
    }

    // ── Boot ────────────────────────────────────────────
    function boot() {
        resize();
        initParticles();
        animate();
        animateCounters();
        initCursor();
        window.addEventListener('resize', () => {
            cancelAnimationFrame(animId);
            resize();
            initParticles();
            animate();
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', boot);
    } else {
        boot();
    }
})();
