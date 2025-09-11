/* ===========================
   Vidushi Global Script (Updated)
   =========================== */

document.addEventListener('DOMContentLoaded', () => {
  setActiveNav();
  initFloatingGlow();

  initHomeAnimations();        // index.html
  initTranslatePage();         // translate.html
  initGrammarInteractions();   // grammar.html
  initHistoryInteractions();   // history.html
  initAuthForms();             // signin.html / signup.html

  respectReducedMotion();
});

/* ========== Navigation ========== */
function setActiveNav() {
  const current = (location.pathname.split('/').pop() || 'index.html').toLowerCase();
  document.querySelectorAll('.nav-link').forEach(link => {
    const href = (link.getAttribute('href') || '').toLowerCase();
    if (href === current) link.classList.add('active');
  });
}

/* ========== Floating Glow Animation ========== */
function initFloatingGlow() {
  const glows = document.querySelectorAll('.floating-glow');
  if (!glows.length) return;

  glows.forEach(glow => {
    let x = 0, y = 0;
    const tick = () => {
      x += (Math.random() - 0.5) * 2;
      y += (Math.random() - 0.5) * 2;
      glow.style.transform = `translate(${x}px, ${y}px)`;
    };
    const id = setInterval(tick, 50);
    glow.dataset.intervalId = String(id);
  });
}

/* ========== Reduced Motion Preference ========== */
function respectReducedMotion() {
  const media = window.matchMedia('(prefers-reduced-motion: reduce)');
  if (media.matches) {
    // Stop floating intervals if any
    document.querySelectorAll('.floating-glow').forEach(glow => {
      const id = glow.dataset.intervalId;
      if (id) clearInterval(Number(id));
      glow.style.transform = 'none';
    });
  }
}

/* ========== Home Page Animations (index.html) ========== */
function initHomeAnimations() {
  const animated = document.querySelectorAll('.feature-card, .step-card');
  if (!animated.length) return;

  const io = new IntersectionObserver((entries) => {
    entries.forEach(en => {
      if (en.isIntersecting) {
        en.target.style.opacity = 1;
        en.target.style.transform = 'translateY(0)';
        io.unobserve(en.target);
      }
    });
  }, { threshold: 0.1 });

  animated.forEach(el => {
    el.style.opacity = 0;
    el.style.transform = 'translateY(20px)';
    el.style.transition = 'all 0.4s ease-out';
    io.observe(el);
  });
}

/* ========== Translate Page (translate.html) ========== */
function initTranslatePage() {
  const methodCards = document.querySelectorAll('.method-card');
  const ta = document.querySelector('.sanskrit-input');
  const output = document.getElementById('english-text');
  const analysis = document.getElementById('word-analysis');

  if (methodCards.length) {
    methodCards.forEach(card => {
      card.setAttribute('tabindex', '0');
      card.addEventListener('click', () => highlightMethod(card));
      card.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          highlightMethod(card);
        }
      });
    });
  }

  if (ta && output) {
    ta.addEventListener('input', () => {
      // Temporary demo translation: reverse string
      output.textContent = ta.value.split('').reverse().join('');
      updateAnalysis(ta.value, analysis);
    });
    // Initialize empty state
    updateAnalysis('', analysis);
  }
}

function highlightMethod(card) {
  document.querySelectorAll('.method-card').forEach(c => c.style.borderColor = 'transparent');
  card.style.borderColor = 'var(--neon-teal)';
}

function updateAnalysis(text, container) {
  if (!container) return;
  const trimmed = (text || '').trim();
  if (!trimmed) {
    container.innerHTML = '<div class="card" style="padding:1rem;opacity:.85">No input yet. Type Sanskrit to see analysis.</div>';
    return;
  }
  const parts = trimmed.split(/\s+/);
  container.innerHTML = parts.map(word => `
    <div class="word-card">
      <div class="word-header">
        <span class="sanskrit-word">${escapeHTML(word)}</span>
        <span class="word-type">${getRandomWordType()}</span>
      </div>
      <div class="word-details">
        <div class="detail">Root: ${getRandomRoot()}</div>
        <div class="detail">Case: ${getRandomCase()}</div>
      </div>
    </div>
  `).join('');
}

// Demo data functions (placeholders)
function getRandomWordType() {
  const types = ['Noun', 'Verb', 'Adjective', 'Pronoun'];
  return types[Math.floor(Math.random() * types.length)];
}
function getRandomRoot() {
  const roots = ['√कृ', '√गम्', '√दृश्', '√भू'];
  return roots[Math.floor(Math.random() * roots.length)];
}
function getRandomCase() {
  const cases = ['Nominative', 'Accusative', 'Instrumental', 'Dative'];
  return cases[Math.floor(Math.random() * cases.length)];
}

/* ========== Grammar Page (grammar.html) ========== */
function initGrammarInteractions() {
  const headers = document.querySelectorAll('.rule-header');
  if (!headers.length) return;

  headers.forEach(h => {
    h.setAttribute('role', 'button');
    h.setAttribute('tabindex', '0');
    h.setAttribute('aria-expanded', 'false');

    h.addEventListener('click', toggleRuleCard);
    h.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        toggleRuleCard.call(h, e);
      }
    });
  });

  // Visual cards entrance animation
  const visuals = document.querySelectorAll('.visual-card');
  if (visuals.length) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach(en => {
        if (en.isIntersecting) {
          en.target.style.opacity = 1;
          en.target.style.transform = 'translateY(0)';
          io.unobserve(en.target);
        }
      });
    }, { threshold: 0.1 });

    visuals.forEach(card => {
      card.style.opacity = 0;
      card.style.transform = 'translateY(20px)';
      card.style.transition = 'all 0.4s ease-out';
      io.observe(card);
    });
  }
}

function toggleRuleCard() {
  const card = this.closest('.rule-card');
  const wasActive = card.classList.contains('active');

  // Close all
  document.querySelectorAll('.rule-card').forEach(c => c.classList.remove('active'));

  // Toggle current
  if (!wasActive) {
    card.classList.add('active');
    this.setAttribute('aria-expanded', 'true');
  } else {
    this.setAttribute('aria-expanded', 'false');
  }

  // Rotate icon
  const icon = card.querySelector('.rule-icon');
  if (icon) icon.style.transform = card.classList.contains('active') ? 'rotate(180deg)' : 'rotate(0deg)';
}

/* ========== History Page (history.html) ========== */
function initHistoryInteractions() {
  const items = document.querySelectorAll('.timeline-item');
  const search = document.querySelector('#search-translations') || document.querySelector('.search-input');

  if (items.length) {
    items.forEach(item => {
      item.setAttribute('tabindex', '0');
      item.setAttribute('aria-expanded', 'false');

      item.addEventListener('click', () => toggleTimeline(item));
      item.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          toggleTimeline(item);
        }
      });
    });
  }

  if (search) {
    search.addEventListener('input', () => {
      const term = (search.value || '').toLowerCase();
      items.forEach(item => {
        const text = item.innerText.toLowerCase();
        item.style.display = text.includes(term) ? 'block' : 'none';
      });
    });
  }
}

function toggleTimeline(item) {
  const expanded = item.classList.toggle('expanded');
  item.setAttribute('aria-expanded', String(expanded));
}

/* ========== Auth Forms (signin.html, signup.html) ========== */
function initAuthForms() {
  const form = document.querySelector('.auth-form');
  if (!form) return;

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    clearAuthErrors();

    // Shared fields
    const emailEl = form.querySelector('#email');
    const passwordEl = form.querySelector('#password');

    // Signup-specific fields
    const nameEl = form.querySelector('#name');
    const confirmPasswordEl = form.querySelector('#confirm-password');

    // Basic validations
    if (nameEl && !nameEl.value.trim()) {
      showError('Please enter your full name');
      markInvalid(nameEl);
      return;
    }
    if (!emailEl || !emailEl.value.trim()) {
      showError('Please enter your email address');
      if (emailEl) markInvalid(emailEl);
      return;
    }
    if (!validateEmail(emailEl.value)) {
      showError('Please enter a valid email address');
      markInvalid(emailEl);
      return;
    }
    if (!passwordEl || !passwordEl.value) {
      showError('Please enter your password');
      if (passwordEl) markInvalid(passwordEl);
      return;
    }
    if (confirmPasswordEl) {
      if (!confirmPasswordEl.value) {
        showError('Please confirm your password');
        markInvalid(confirmPasswordEl);
        return;
      }
      if (passwordEl.value !== confirmPasswordEl.value) {
        showError('Passwords do not match');
        markInvalid(confirmPasswordEl);
        return;
      }
      if (passwordEl.value.length < 8) {
        showError('Password must be at least 8 characters');
        markInvalid(passwordEl);
        return;
      }
    }

    // If all good (demo)
    // Replace with real submit or navigation
    alert('Form submitted successfully!');
    // window.location.href = 'index.html';
  });
}

/* ========== Shared Validation Helpers ========== */
function validateEmail(email) {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/i;
  return re.test(String(email).toLowerCase());
}

function showError(message) {
  const container = document.getElementById('auth-errors') || document.querySelector('.auth-form');
  const errorDiv = document.createElement('div');
  errorDiv.className = 'auth-error';
  errorDiv.setAttribute('role', 'alert');
  errorDiv.setAttribute('aria-live', 'assertive');
  errorDiv.style.color = 'var(--nova-pink)';
  errorDiv.style.marginBottom = '1rem';
  errorDiv.textContent = message;
  container.prepend(errorDiv);
}

function clearAuthErrors() {
  document.querySelectorAll('.auth-error').forEach(el => el.remove());
  document.querySelectorAll('[aria-invalid="true"]').forEach(el => el.setAttribute('aria-invalid', 'false'));
}

function markInvalid(input) {
  input.setAttribute('aria-invalid', 'true');
  input.focus();
}

/* ========== Security: Escape HTML for dynamic content ========== */
function escapeHTML(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}
/* =======
   Blogs Page Initialization
   ======= */
document.addEventListener('DOMContentLoaded', () => {
  initBlogsPage();
});

function initBlogsPage() {
  const grid = document.getElementById('blogs-grid');
  const search = document.getElementById('blog-search');
  const lang = document.getElementById('blog-language');
  const cat = document.getElementById('blog-category');
  const apply = document.getElementById('blog-apply');

  if (!grid) return;

  function applyFilters() {
    const term = (search?.value || '').toLowerCase().trim();
    const langVal = (lang?.value || 'all');
    const catVal = (cat?.value || 'all');

    grid.querySelectorAll('.blog-card').forEach(card => {
      const inLang = (langVal === 'all') || (card.dataset.lang === langVal);
      const inCat  = (catVal  === 'all') || (card.dataset.category === catVal);

      const text = (card.innerText || '').toLowerCase();
      const inText = !term || text.includes(term);

      const visible = inLang && inCat && inText;
      card.style.display = visible ? 'flex' : 'none';
    });
  }

  apply?.addEventListener('click', applyFilters);
  search?.addEventListener('input', applyFilters);
  lang?.addEventListener('change', applyFilters);
  cat?.addEventListener('change', applyFilters);

  // Initial render
  applyFilters();
}
