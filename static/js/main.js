/**
 * BusEase — Main JavaScript
 * General UI utilities
 */
(function () {
    'use strict';

    // Auto-dismiss alerts after 4s
    setTimeout(function () {
        document.querySelectorAll('.alert:not(.alert-permanent)').forEach(function (el) {
            try { bootstrap.Alert.getInstance(el)?.close(); }
            catch { el.style.transition = 'opacity .5s'; el.style.opacity = '0'; setTimeout(() => el.remove(), 500); }
        });
    }, 4000);

    // Active nav link
    const path = window.location.pathname;
    document.querySelectorAll('.nav-link').forEach(function (link) {
        if (link.getAttribute('href') === path) {
            link.style.color = 'var(--orange)';
        }
    });

    // Min date for all date inputs
    document.querySelectorAll('input[type="date"]').forEach(function (inp) {
        if (!inp.min) inp.min = new Date().toISOString().split('T')[0];
    });

    // Scroll-to-top button
    const btn = document.createElement('button');
    btn.innerHTML = '<i class="bi bi-arrow-up"></i>';
    btn.style.cssText = 'position:fixed;bottom:90px;right:24px;background:#f97316;color:white;border:none;width:40px;height:40px;border-radius:50%;font-size:1rem;cursor:pointer;z-index:998;display:none;align-items:center;justify-content:center;box-shadow:0 4px 12px rgba(249,115,22,.4);transition:all .25s';
    document.body.appendChild(btn);
    window.addEventListener('scroll', () => { btn.style.display = window.scrollY > 300 ? 'flex' : 'none'; });
    btn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
})();
