/**
 * StartupSphere AI — 60fps 3D Tilt, Specular Sheen, Fluted Ring Parallax & Motion
 */
(function () {
    'use strict';

    const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const isFinePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

    // 1. Landing Hero Fluted Ring Parallax (untouched)
    const heroFrame = document.querySelector('.hero-frame');
    const ring = document.querySelector('.luminous-ring');
    if (heroFrame && ring) {
        heroFrame.addEventListener('pointermove', (e) => {
            const rect = heroFrame.getBoundingClientRect();
            const tx = ((e.clientX - rect.left) / rect.width - 0.5) * -32;
            const ty = ((e.clientY - rect.top) / rect.height - 0.5) * -28;
            ring.style.setProperty('--rx', tx.toFixed(1) + 'px');
            ring.style.setProperty('--ry', ty.toFixed(1) + 'px');
        }, { passive: true });
        heroFrame.addEventListener('pointerleave', () => {
            ring.style.setProperty('--rx', '0px');
            ring.style.setProperty('--ry', '0px');
        }, { passive: true });
    }

    // 2. Interactive 3D Tilt + Cursor Specular Sheen on Inner Cards
    if (isFinePointer && !prefersReduced) {
        document.querySelectorAll('.tilt-3d').forEach((card) => {
            card.addEventListener('pointermove', (e) => {
                const rect = card.getBoundingClientRect();
                const px = (e.clientX - rect.left) / rect.width;
                const py = (e.clientY - rect.top) / rect.height;
                const rx = (0.5 - py) * 7;
                const ry = (px - 0.5) * 7;
                card.style.setProperty('--mx', (e.clientX - rect.left).toFixed(0) + 'px');
                card.style.setProperty('--my', (e.clientY - rect.top).toFixed(0) + 'px');
                card.style.transform = `perspective(900px) rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg) translateY(-3px)`;
            }, { passive: true });
            card.addEventListener('pointerleave', () => {
                card.style.transform = '';
            }, { passive: true });
        });
    }

    // 3. Subtle 3D Mouse Tilt on CSS Gyroscope Sculpture
    const gyro = document.querySelector('.gyro-3d-wrap');
    if (gyro && isFinePointer && !prefersReduced) {
        document.addEventListener('pointermove', (e) => {
            const x = (e.clientX / window.innerWidth - 0.5) * 16;
            const y = (0.5 - e.clientY / window.innerHeight) * 16;
            gyro.style.transform = `perspective(900px) rotateX(${y.toFixed(1)}deg) rotateY(${x.toFixed(1)}deg)`;
        }, { passive: true });
    }

    // 4. Native IntersectionObserver reveals
    const revealEls = document.querySelectorAll('.reveal-up');
    if (revealEls.length > 0 && 'IntersectionObserver' in window) {
        const obs = new IntersectionObserver((entries, observer) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('is-visible');
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.08 });
        revealEls.forEach((el) => obs.observe(el));
    } else {
        revealEls.forEach((el) => el.classList.add('is-visible'));
    }

    // 5. Animated KPI Counters
    const counters = document.querySelectorAll('[data-count-to]');
    if (counters.length > 0 && 'IntersectionObserver' in window) {
        const cObs = new IntersectionObserver((entries, observer) => {
            entries.forEach((entry) => {
                if (!entry.isIntersecting) return;
                const el = entry.target;
                const target = parseFloat(el.dataset.countTo || '0');
                const suffix = el.dataset.suffix || '';
                const start = performance.now();
                const dur = 850;
                function step(now) {
                    const p = Math.min(1, (now - start) / dur);
                    const eased = 1 - Math.pow(1 - p, 3);
                    el.textContent = Math.round(target * eased) + suffix;
                    if (p < 1) requestAnimationFrame(step);
                    else el.textContent = target + suffix;
                }
                requestAnimationFrame(step);
                observer.unobserve(el);
            });
        }, { threshold: 0.25 });
        counters.forEach((c) => cObs.observe(c));
    }

    // 6. Report Markdown Prose Formatter
    document.querySelectorAll('.rich-prose[data-md="true"]').forEach((el) => {
        let html = el.innerHTML;
        html = html.replace(/(?:^|<br\s*\/?>)\s*###\s*(.*?)(?=<br\s*\/?>|$)/gi, '<h4>$1</h4>');
        html = html.replace(/(?:^|<br\s*\/?>)\s*##\s*(.*?)(?=<br\s*\/?>|$)/gi, '<h4>$1</h4>');
        html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        html = html.replace(/(?:^|<br\s*\/?>)\s*[\*\-]\s+(.*?)(?=<br\s*\/?>|$)/g, '<li>$1</li>');
        html = html.replace(/(<li>.*?<\/li>)(?:\s*<br\s*\/?>\s*)*(?=<li>)/gs, '$1');
        html = html.replace(/(<li>.*?<\/li>)+/gs, '<ul>$&</ul>');
        html = html.replace(/(?:<br\s*\/?>\s*)+(<\/?(?:h4|ul|li)>)/gi, '$1');
        html = html.replace(/(<\/(?:h4|ul)>)(?:\s*<br\s*\/?>)+/gi, '$1');
        el.innerHTML = html;
    });
})();
