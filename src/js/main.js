/* ==========================================================================
   LEOMOTORS - Interações do Site Institucional e Manual da Marca
   ========================================================================== */

(function () {
  'use strict';

  const CONFIG = window.LeoMotorsConfig || null;
  const TRACKING = window.LeoMotorsTracking || null;
  const WHATSAPP_NUMBER = CONFIG ? CONFIG.business.phoneWa : '5561984122993';

  // Atualização dinâmica de anos desde a fundação (1998) e ano do rodapé
  const currentYear = new Date().getFullYear();
  document.querySelectorAll('[data-years-since]').forEach((el) => {
    const startYear = parseInt(el.getAttribute('data-years-since'), 10);
    if (!Number.isNaN(startYear) && currentYear >= startYear) {
      el.textContent = String(currentYear - startYear);
    }
  });
  document.querySelectorAll('[data-current-year]').forEach((el) => {
    el.textContent = String(currentYear);
  });

  // Toast helper
  const toastEl = document.getElementById('toast');
  let toastTimer = null;
  function showToast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove('show'), 3200);
  }

  function buildWhatsAppUrl(text) {
    if (CONFIG && typeof CONFIG.buildWhatsAppUrl === 'function') {
      return CONFIG.buildWhatsAppUrl(text);
    }
    return `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(text)}`;
  }

  // --------------------------------------------------------------------------
  // 1. Header Fixo com Sombra no Scroll & Mobile Drawer
  // --------------------------------------------------------------------------
  const siteHeader = document.getElementById('siteHeader');
  if (siteHeader) {
    const onScrollHeader = () => {
      siteHeader.classList.toggle('scrolled', window.scrollY > 20);
    };
    window.addEventListener('scroll', onScrollHeader, { passive: true });
    onScrollHeader();
  }

  // Scroll-spy e destaque ativo nos links da navbar
  const navLinks = Array.from(document.querySelectorAll('.nav-links a[href^="#"]'));
  const navTargets = navLinks
    .map((link) => {
      const href = link.getAttribute('href');
      const el = href ? document.querySelector(href) : null;
      return el ? { id: href, link, el } : null;
    })
    .filter(Boolean);

  if (navTargets.length > 0) {
    let manualLockUntil = 0;
    let navRaf = null;

    function setActiveNav(id) {
      navTargets.forEach((item) => {
        item.link.classList.toggle('active', item.id === id);
      });
    }

    function updateNavOnScroll() {
      if (Date.now() < manualLockUntil) return;
      const headerHeight = siteHeader ? siteHeader.offsetHeight : 78;
      const nearBottom = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 24;
      if (nearBottom) {
        setActiveNav(navTargets[navTargets.length - 1].id);
        return;
      }

      const probe = window.scrollY + headerHeight + 120;
      let currentId = navTargets[0].id;
      for (let i = 0; i < navTargets.length; i++) {
        if (navTargets[i].el.offsetTop <= probe) {
          currentId = navTargets[i].id;
        }
      }
      setActiveNav(currentId);
    }

    navTargets.forEach((item) => {
      item.link.addEventListener('click', () => {
        setActiveNav(item.id);
        manualLockUntil = Date.now() + 700;
      });
    });

    window.addEventListener('hashchange', () => {
      if (window.location.hash && navTargets.some((t) => t.id === window.location.hash)) {
        setActiveNav(window.location.hash);
      }
    });

    window.addEventListener(
      'scroll',
      () => {
        if (navRaf) cancelAnimationFrame(navRaf);
        navRaf = requestAnimationFrame(updateNavOnScroll);
      },
      { passive: true }
    );

    if (window.location.hash && navTargets.some((t) => t.id === window.location.hash)) {
      setActiveNav(window.location.hash);
    } else {
      updateNavOnScroll();
    }
  }

  const navToggle = document.getElementById('navToggle');
  const navClose = document.getElementById('navClose');
  const mobileDrawer = document.getElementById('mobileDrawer');

  function toggleDrawer(open) {
    if (!mobileDrawer || !navToggle) return;
    mobileDrawer.classList.toggle('open', open);
    mobileDrawer.setAttribute('aria-hidden', String(!open));
    navToggle.setAttribute('aria-expanded', String(open));
    document.body.style.overflow = open ? 'hidden' : '';
  }

  if (navToggle && mobileDrawer) {
    navToggle.addEventListener('click', () => toggleDrawer(true));
    if (navClose) navClose.addEventListener('click', () => toggleDrawer(false));
    mobileDrawer.addEventListener('click', (e) => {
      if (e.target === mobileDrawer) toggleDrawer(false);
    });
    mobileDrawer.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => toggleDrawer(false));
    });
  }

  // --------------------------------------------------------------------------
  // 2. Modal Enxuto dos Servicos (fonte centralizada em js/config.js)
  // --------------------------------------------------------------------------
  const SERVICE_MODAL_DATA = CONFIG && CONFIG.services ? CONFIG.services : {};

  const serviceModal = document.getElementById('serviceModal');
  const modalImg = document.getElementById('modalImg');
  const modalBadge = document.getElementById('modalBadge');
  const modalTitle = document.getElementById('modalTitle');
  const modalDesc = document.getElementById('modalDesc');
  const modalBullets = document.getElementById('modalBullets');
  const modalWaBtn = document.getElementById('modalWaBtn');
  const modalWaLabel = document.getElementById('modalWaLabel');
  const modalPageLink = document.getElementById('modalPageLink');
  const modalClose = document.getElementById('modalClose');
  const modalCloseSecondary = document.getElementById('modalCloseSecondary');

  function closeServiceModal() {
    if (!serviceModal) return;
    serviceModal.classList.remove('open');
    serviceModal.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }

  document.querySelectorAll('.svc-card[data-service]').forEach((card) => {
    card.addEventListener('click', () => {
      const key = card.getAttribute('data-service');
      const data = SERVICE_MODAL_DATA[key];
      if (!data || !serviceModal) return;

      const root = CONFIG && typeof CONFIG.getRootPrefix === 'function' ? CONFIG.getRootPrefix() : './';
      if (modalImg) {
        modalImg.src = root + (data.webp || data.img);
        modalImg.alt = data.title;
      }
      if (modalBadge) modalBadge.textContent = data.badge;
      if (modalTitle) modalTitle.textContent = data.title;
      if (modalDesc) modalDesc.textContent = data.desc;
      if (modalBullets) {
        modalBullets.innerHTML = data.bullets.map((b) => `<li>${b}</li>`).join('');
      }
      if (modalWaLabel) modalWaLabel.textContent = data.ctaLabel;
      if (modalWaBtn) {
        const waMsg =
          data.waMessage ||
          `Olá! Acessei o site da Leo Motors e gostaria de informações sobre ${data.title}.`;
        modalWaBtn.href = buildWhatsAppUrl(waMsg);
        modalWaBtn.setAttribute('data-service-name', data.slug || key);
        modalWaBtn.setAttribute('data-wa-message', waMsg);
      }
      if (modalPageLink && data.pagePath) {
        modalPageLink.href = root + data.pagePath;
      }

      if (TRACKING && typeof TRACKING.trackEvent === 'function') {
        TRACKING.trackEvent('service_view', {
          service_name: data.slug || key,
          view_source: 'home_modal'
        });
      }

      serviceModal.classList.add('open');
      serviceModal.setAttribute('aria-hidden', 'false');
      document.body.style.overflow = 'hidden';
    });
  });

  if (modalClose) modalClose.addEventListener('click', closeServiceModal);
  if (modalCloseSecondary) modalCloseSecondary.addEventListener('click', closeServiceModal);
  if (serviceModal) {
    serviceModal.addEventListener('click', (e) => {
      if (e.target === serviceModal) closeServiceModal();
    });
  }

  // --------------------------------------------------------------------------
  // 3. Lightbox Interativo da Galeria (Anterior / Próximo, Teclado & Swipe)
  // --------------------------------------------------------------------------
  const lightboxModal = document.getElementById('lightboxModal');
  const lightboxImg = document.getElementById('lightboxImg');
  const lightboxCaption = document.getElementById('lightboxCaption');
  const lightboxCounter = document.getElementById('lightboxCounter');
  const lightboxClose = document.getElementById('lightboxClose');
  const lightboxPrev = document.getElementById('lightboxPrev');
  const lightboxNext = document.getElementById('lightboxNext');

  let lightboxItems = [];
  let lightboxIndex = 0;

  function renderLightboxItem() {
    if (!lightboxImg || !lightboxItems.length) return;
    const item = lightboxItems[lightboxIndex];
    lightboxImg.src = item.src;
    lightboxImg.alt = item.caption || 'Foto LeoMotors';
    if (lightboxCaption) lightboxCaption.textContent = item.caption || '';

    const hasMultiple = lightboxItems.length > 1;
    if (lightboxPrev) lightboxPrev.classList.toggle('hidden', !hasMultiple);
    if (lightboxNext) lightboxNext.classList.toggle('hidden', !hasMultiple);
    if (lightboxCounter) {
      lightboxCounter.textContent = hasMultiple ? `${lightboxIndex + 1} / ${lightboxItems.length}` : '';
    }
  }

  function stepLightbox(delta) {
    if (lightboxItems.length <= 1) return;
    lightboxIndex = (lightboxIndex + delta + lightboxItems.length) % lightboxItems.length;
    renderLightboxItem();
  }

  function closeLightbox() {
    if (!lightboxModal) return;
    lightboxModal.classList.remove('open');
    lightboxModal.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }

  document.querySelectorAll('.gallery-card').forEach((card) => {
    card.addEventListener('click', () => {
      if (!lightboxModal || !lightboxImg) return;
      const scope = card.closest('section') || document;
      const groupCards = Array.from(scope.querySelectorAll('.gallery-card[data-full]'));
      lightboxItems = groupCards.map((c) => ({
        src: c.getAttribute('data-full') || '',
        caption: c.getAttribute('data-caption') || ''
      }));
      lightboxIndex = Math.max(0, groupCards.indexOf(card));
      renderLightboxItem();

      lightboxModal.classList.add('open');
      lightboxModal.setAttribute('aria-hidden', 'false');
      document.body.style.overflow = 'hidden';
    });
  });

  if (lightboxPrev) lightboxPrev.addEventListener('click', (e) => { e.stopPropagation(); stepLightbox(-1); });
  if (lightboxNext) lightboxNext.addEventListener('click', (e) => { e.stopPropagation(); stepLightbox(1); });
  if (lightboxClose) lightboxClose.addEventListener('click', closeLightbox);
  if (lightboxModal) {
    lightboxModal.addEventListener('click', (e) => {
      if (e.target === lightboxModal) closeLightbox();
    });

    let touchStartX = 0;
    lightboxModal.addEventListener('touchstart', (e) => {
      if (e.changedTouches && e.changedTouches.length) {
        touchStartX = e.changedTouches[0].clientX;
      }
    }, { passive: true });
    lightboxModal.addEventListener('touchend', (e) => {
      if (!e.changedTouches || !e.changedTouches.length) return;
      const dx = e.changedTouches[0].clientX - touchStartX;
      if (Math.abs(dx) > 40) {
        stepLightbox(dx < 0 ? 1 : -1);
      }
    }, { passive: true });
  }

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeServiceModal();
      closeLightbox();
      toggleDrawer(false);
    } else if (lightboxModal && lightboxModal.classList.contains('open')) {
      if (e.key === 'ArrowRight') stepLightbox(1);
      if (e.key === 'ArrowLeft') stepLightbox(-1);
    }
  });

  // --------------------------------------------------------------------------
  // 4. Carrosséis Horizontais (Avaliações #proofTrack e Estrutura #structureTrack)
  // --------------------------------------------------------------------------
  function initHorizontalCarousel({ track, prevBtn, nextBtn, dotsEl, itemSelector, intervalMs }) {
    if (!track) return;
    const cards = Array.from(track.querySelectorAll(itemSelector));
    if (!cards.length) return;
    const prefersReducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let activeIndex = 0;
    let autoTimer = null;
    let scrollRaf = null;

    function getStepWidth() {
      const styles = window.getComputedStyle(track);
      const gap = parseFloat(styles.columnGap || styles.gap || '18') || 18;
      return cards[0].getBoundingClientRect().width + gap;
    }

    function getMaxScroll() {
      return Math.max(0, track.scrollWidth - track.clientWidth);
    }

    function getMaxIndex() {
      const step = getStepWidth();
      if (step <= 0) return Math.max(0, cards.length - 1);
      return Math.max(0, Math.ceil(getMaxScroll() / step - 0.15));
    }

    function updateDots(idx) {
      if (!dotsEl) return;
      const dots = dotsEl.querySelectorAll('.proof-dot');
      dots.forEach((dot, i) => {
        const isCurrent = i === idx;
        dot.classList.toggle('active', isCurrent);
        dot.setAttribute('aria-current', isCurrent ? 'true' : 'false');
      });
    }

    function scrollToIndex(idx) {
      const maxIdx = getMaxIndex();
      let target = idx;
      if (target > maxIdx) target = 0;
      if (target < 0) target = maxIdx;
      activeIndex = target;
      const targetLeft = Math.min(target * getStepWidth(), getMaxScroll());
      track.scrollTo({ left: targetLeft, behavior: prefersReducedMotion ? 'auto' : 'smooth' });
      updateDots(activeIndex);
    }

    function buildDots() {
      if (!dotsEl) return;
      const count = getMaxIndex() + 1;
      dotsEl.innerHTML = '';
      for (let i = 0; i < count; i++) {
        const dot = document.createElement('button');
        dot.type = 'button';
        dot.className = 'proof-dot' + (i === activeIndex ? ' active' : '');
        dot.setAttribute('aria-label', `Ir para slide ${i + 1}`);
        dot.addEventListener('click', () => {
          scrollToIndex(i);
          restartAuto();
        });
        dotsEl.appendChild(dot);
      }
      if (activeIndex >= count) activeIndex = count - 1;
      updateDots(activeIndex);
    }

    function syncActiveFromScroll() {
      const step = getStepWidth();
      if (step <= 0) return;
      const maxIdx = getMaxIndex();
      const maxScroll = getMaxScroll();
      const idx = maxScroll > 0 && track.scrollLeft >= maxScroll - 8
        ? maxIdx
        : Math.min(maxIdx, Math.max(0, Math.round(track.scrollLeft / step)));
      if (idx !== activeIndex) {
        activeIndex = idx;
        updateDots(activeIndex);
      }
    }

    track.addEventListener('scroll', () => {
      if (scrollRaf) cancelAnimationFrame(scrollRaf);
      scrollRaf = requestAnimationFrame(syncActiveFromScroll);
    }, { passive: true });

    if (prevBtn) {
      prevBtn.addEventListener('click', () => {
        scrollToIndex(activeIndex - 1);
        restartAuto();
      });
    }

    if (nextBtn) {
      nextBtn.addEventListener('click', () => {
        scrollToIndex(activeIndex + 1);
        restartAuto();
      });
    }

    function stopAuto() {
      if (autoTimer) {
        clearInterval(autoTimer);
        autoTimer = null;
      }
    }

    function startAuto() {
      if (prefersReducedMotion || autoTimer) return;
      autoTimer = setInterval(() => {
        scrollToIndex(activeIndex + 1);
      }, intervalMs);
    }

    function restartAuto() {
      stopAuto();
      startAuto();
    }

    const wrap = track.closest('.proof-carousel-wrap, .structure-carousel-wrap') || track;
    wrap.addEventListener('mouseenter', stopAuto);
    wrap.addEventListener('mouseleave', startAuto);
    wrap.addEventListener('focusin', stopAuto);
    wrap.addEventListener('focusout', startAuto);
    track.addEventListener('touchstart', stopAuto, { passive: true });

    window.addEventListener('resize', buildDots);
    buildDots();
    startAuto();
  }

  initHorizontalCarousel({
    track: document.getElementById('proofTrack'),
    prevBtn: document.getElementById('proofPrev'),
    nextBtn: document.getElementById('proofNext'),
    dotsEl: document.getElementById('proofDots'),
    itemSelector: '.proof-card',
    intervalMs: 6000
  });

  initHorizontalCarousel({
    track: document.getElementById('structureTrack'),
    prevBtn: document.getElementById('structurePrev'),
    nextBtn: document.getElementById('structureNext'),
    dotsEl: document.getElementById('structureDots'),
    itemSelector: '.gallery-card',
    intervalMs: 4200
  });

  // --------------------------------------------------------------------------
  // 6. Formulário de Pré-Agendamento / Orçamento Rápido (via WhatsApp)
  // --------------------------------------------------------------------------
  const quoteForm = document.getElementById('quoteForm');
  const formFeedback = document.getElementById('formFeedback');

  function cleanText(val, maxLen) {
    return String(val || '')
      .replace(/[<>]/g, '')
      .replace(/\s+/g, ' ')
      .trim()
      .slice(0, maxLen);
  }

  function buildQuoteMessage() {
    if (!quoteForm) return { ok: false, error: 'Formulário indisponível.' };
    const nome = cleanText(quoteForm.nome ? quoteForm.nome.value : '', 80);
    const telefone = cleanText(quoteForm.telefone ? quoteForm.telefone.value : '', 30);
    const veiculo = cleanText(quoteForm.veiculo ? quoteForm.veiculo.value : '', 80);
    const servico = cleanText(quoteForm.servico ? quoteForm.servico.value : '', 80);
    const mensagem = cleanText(quoteForm.mensagem ? quoteForm.mensagem.value : '', 400);

    if (nome.length < 2) {
      return { ok: false, error: 'Informe seu nome completo (mínimo de 2 caracteres).' };
    }
    const phoneDigits = telefone.replace(/\D/g, '');
    if (phoneDigits.length < 10 || phoneDigits.length > 13) {
      return { ok: false, error: 'Informe um telefone ou WhatsApp válido com DDD.' };
    }
    if (!servico) {
      return { ok: false, error: 'Selecione o serviço desejado para continuar.' };
    }

    const lines = [
      'Olá Leo Motors! Acessei o site e gostaria de solicitar um orçamento:',
      `• Nome: ${nome}`,
      `• Telefone: ${telefone}`,
      `• Serviço: ${servico}`
    ];
    if (veiculo) lines.push(`• Veículo: ${veiculo}`);
    if (mensagem) lines.push(`• Detalhes: ${mensagem}`);
    return {
      ok: true,
      text: lines.join('\n'),
      meta: {
        serviceName:
          CONFIG && typeof CONFIG.normalizeServiceSlug === 'function'
            ? CONFIG.normalizeServiceSlug(servico)
            : servico,
        hasVehicleInfo: Boolean(veiculo)
      }
    };
  }

  function setFeedback(type, text) {
    if (!formFeedback) return;
    formFeedback.className = `form-feedback show ${type}`;
    formFeedback.textContent = text;
  }

  if (quoteForm) {
    quoteForm.addEventListener(
      'focusin',
      () => {
        if (TRACKING && typeof TRACKING.trackFormStart === 'function') {
          TRACKING.trackFormStart(quoteForm.id || 'quoteForm');
        }
      },
      { once: true }
    );

    quoteForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const res = buildQuoteMessage();
      if (!res.ok) {
        setFeedback('error', res.error);
        return;
      }

      if (TRACKING && typeof TRACKING.trackFormSubmit === 'function') {
        TRACKING.trackFormSubmit({
          formId: quoteForm.id || 'quoteForm',
          serviceName: res.meta.serviceName,
          hasVehicleInfo: res.meta.hasVehicleInfo,
          formLocation: quoteForm.getAttribute('data-form-location') || 'contact_form'
        });
      }

      setFeedback(
        'success',
        'Mensagem preparada! O WhatsApp será aberto para você revisar e confirmar o envio.'
      );
      window.open(buildWhatsAppUrl(res.text), '_blank', 'noopener,noreferrer');
    });
  }

  // --------------------------------------------------------------------------
  // 7. Clique-para-copiar HEX no Manual da Marca
  // --------------------------------------------------------------------------
  document.querySelectorAll('.swatch-card[data-copy]').forEach((card) => {
    card.addEventListener('click', () => {
      const hex = card.getAttribute('data-copy');
      if (!hex) return;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(hex).then(() => {
          showToast(`Cor ${hex} copiada!`);
        });
      } else {
        showToast(`Cor selecionada: ${hex}`);
      }
    });
  });

  // --------------------------------------------------------------------------
  // 8. Scroll Reveal (IntersectionObserver)
  // --------------------------------------------------------------------------
  const revealEls = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && revealEls.length > 0) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12 }
    );
    revealEls.forEach((el) => observer.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add('visible'));
  }
})();
