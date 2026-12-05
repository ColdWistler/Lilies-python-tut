/* ─────────────────────────────────────────────────────────────
   Shared helpers for the herbarium guide.
   ───────────────────────────────────────────────────────────── */

/**
 * Render one lily petal as an SVG <path>, pointing up the +Y axis
 * from the origin, so callers can rotate it into place.
 */
function petalPath(w, len) {
    // A simple teardrop blade from base (0,0) to tip (0,-len)
    return `
    M 0 0
    C ${-w} ${-len * 0.25}, ${-w * 1.05} ${-len * 0.72}, 0 ${-len}
    C ${w * 1.05} ${-len * 0.72}, ${w} ${-len * 0.25}, 0 0
    Z`;
}

/**
 * Build a full lily SVG group: stem, leaves, and n petals rotated
 * evenly around the flower centre, inner whorl smaller.
 * Returns an SVG string.
 */
function lilySVG(opts) {
    const o = Object.assign({
        cx: 60, cy: 46, scale: 1, petals: 6, color: '#c2445e', tip: '#fbf8f1',
        leaf: '#5f7a4e', stem: '#6d7f52', showStem: true, extraClasses: ''
    }, opts || {});

    let petalsSvg = '';
    const n = Math.max(0, o.petals);
    for (let i = 0; i < n; i++) {
        const angle = (360 / 6) * i; // spread over a full whorl of six
        const inner = i >= 3;
        const r = inner ? 8 : 12;
        const len = (inner ? 20 : 26) * o.scale;
        const opacity = inner ? 0.85 : 1;
        petalsSvg += `
        <g transform="rotate(${angle} ${o.cx} ${o.cy})">
            <path d="${petalPath(r, len)}"
                  transform="translate(${o.cx} ${o.cy})"
                  fill="${inner ? o.tip : o.color}" stroke="${o.crimson || '#a8324f'}"
                  stroke-opacity="0.25" stroke-width="0.6" opacity="${opacity}" />
        </g>`;
    }

    const stemSvg = o.showStem ? `
        <path d="M ${o.cx} ${o.cy + 18 * o.scale} C ${o.cx - 2} ${o.cy + 34 * o.scale}, ${o.cx + 2} ${o.cy + 46 * o.scale}, ${o.cx} ${o.cy + 56 * o.scale}"
              stroke="${o.stem}" stroke-width="2.2" fill="none" stroke-linecap="round" />
        <path d="M ${o.cx} ${o.cy + 38 * o.scale} C ${o.cx - 14} ${o.cy + 34 * o.scale}, ${o.cx - 20} ${o.cy + 28 * o.scale}, ${o.cx - 24} ${o.cy + 20 * o.scale}
                 C ${o.cx - 16} ${o.cy + 30 * o.scale}, ${o.cx - 8} ${o.cx && o.cy + 36 * o.scale}, ${o.cx} ${o.cy + 40 * o.scale} Z"
              fill="${o.leaf}" opacity="0.9" />` : '';

    return `<svg viewBox="0 0 120 120" width="100%" style="max-width:180px;display:block" class="${o.extraClasses}" role="img" aria-label="a lily">
        ${stemSvg}
        <circle cx="${o.cx}" cy="${o.cy}" r="3.4" fill="${o.leaf}" />
        ${petalsSvg}
    </svg>`;
}

/**
 * Simple sequential entrance for a list of elements.
 */
function staggerIn(selector, delayStep) {
    const els = document.querySelectorAll(selector);
    els.forEach((el, i) => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(8px)';
        setTimeout(() => {
            el.style.transition = 'opacity .4s ease, transform .4s ease';
            el.style.opacity = '1';
            el.style.transform = 'translateY(0)';
        }, i * (delayStep || 60));
    });
}

/* Copy-to-clipboard with graceful fallback */
async function copyText(text, btn) {
    try {
        await navigator.clipboard.writeText(text);
    } catch (e) {
        const ta = document.createElement('textarea');
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        ta.remove();
    }
    if (btn) {
        const original = btn.textContent;
        btn.textContent = 'Copied ✓';
        setTimeout(() => { btn.textContent = original; }, 1600);
    }
}