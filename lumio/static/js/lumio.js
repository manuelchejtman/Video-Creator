/* ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   LUMIO — JavaScript
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */

// ── Copy to clipboard ─────────────────────────────────────

function copyText(text, btn) {
  navigator.clipboard.writeText(text).then(() => {
    const icon = btn.querySelector('i');
    const original = icon.className;
    icon.className = 'bi bi-check2';
    btn.classList.add('text-success');
    setTimeout(() => {
      icon.className = original;
      btn.classList.remove('text-success');
    }, 2000);
  }).catch(() => {
    // Fallback for older browsers
    const el = document.createElement('textarea');
    el.value = text;
    el.style.position = 'fixed';
    el.style.opacity = '0';
    document.body.appendChild(el);
    el.select();
    document.execCommand('copy');
    document.body.removeChild(el);
    const icon = btn.querySelector('i');
    const original = icon.className;
    icon.className = 'bi bi-check2';
    btn.classList.add('text-success');
    setTimeout(() => {
      icon.className = original;
      btn.classList.remove('text-success');
    }, 2000);
  });
}

// ── Toggle favorite ───────────────────────────────────────

function toggleFavorite(contentId, btn) {
  fetch(`/contenido/${contentId}/favorito`, {
    method: 'POST',
    headers: { 'X-Requested-With': 'XMLHttpRequest' }
  })
  .then(r => r.json())
  .then(data => {
    const icon = btn.querySelector('i');
    if (data.favorite) {
      icon.className = 'bi bi-star-fill';
      btn.classList.add('active', 'text-accent');
    } else {
      icon.className = 'bi bi-star';
      btn.classList.remove('active', 'text-accent');
    }
  })
  .catch(err => console.error('Error toggling favorite:', err));
}

// ── Copy all results ──────────────────────────────────────

function copyAll() {
  const results = document.querySelectorAll('.result-content');
  if (!results.length) return;
  const allText = Array.from(results).map((el, i) => {
    const header = el.closest('.lumio-result-card')
                     ?.querySelector('.platform-badge')?.textContent?.trim();
    return `━━━ ${header || 'Plataforma ' + (i+1)} ━━━\n${el.textContent}`;
  }).join('\n\n');

  navigator.clipboard.writeText(allText).then(() => {
    showToast('Todo el contenido copiado al portapapeles');
  });
}

// ── Toast notification ────────────────────────────────────

function showToast(msg, type = 'success') {
  const existing = document.getElementById('lumio-toast');
  if (existing) existing.remove();

  const toast = document.createElement('div');
  toast.id = 'lumio-toast';
  toast.style.cssText = `
    position: fixed; bottom: 1.5rem; right: 1.5rem; z-index: 9999;
    background: #1e2640; border: 1px solid #253047;
    color: #E8ECF0; padding: 0.75rem 1.25rem;
    border-radius: 10px; font-size: 0.875rem; font-weight: 500;
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
    animation: toastIn 0.25s ease;
  `;
  toast.innerHTML = `<i class="bi bi-check-circle text-success me-2"></i>${msg}`;
  document.body.appendChild(toast);
  setTimeout(() => {
    toast.style.animation = 'toastOut 0.25s ease forwards';
    setTimeout(() => toast.remove(), 250);
  }, 2500);
}

// Toast animations
const toastStyle = document.createElement('style');
toastStyle.textContent = `
  @keyframes toastIn  { from { opacity:0; transform: translateY(10px); } to { opacity:1; transform: translateY(0); } }
  @keyframes toastOut { from { opacity:1; transform: translateY(0); } to { opacity:0; transform: translateY(10px); } }
`;
document.head.appendChild(toastStyle);

// ── Password toggle ───────────────────────────────────────

function togglePassword(inputId, btn) {
  const input = document.getElementById(inputId);
  const icon  = btn.querySelector('i');
  if (input.type === 'password') {
    input.type = 'text';
    icon.className = 'bi bi-eye-slash';
  } else {
    input.type = 'password';
    icon.className = 'bi bi-eye';
  }
}

// ── Auto-dismiss alerts ───────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
  // Auto dismiss success/info alerts after 4s
  document.querySelectorAll('.lumio-alert-success, .lumio-alert-info').forEach(alert => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      bsAlert?.close();
    }, 4000);
  });

  // Smooth scroll for anchor links
  document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', e => {
      const target = document.querySelector(a.getAttribute('href'));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });
});
