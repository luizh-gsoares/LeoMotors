/* ==========================================================================
   LEOMOTORS - Gerenciador de Consentimento LGPD + Google Consent Mode v2
   Sem caixas pre-marcadas; recusa com a mesma facilidade do aceite.
   ========================================================================== */

(function (global) {
  'use strict';

  const STORAGE_KEY = 'leomotors_consent_v1';
  global.dataLayer = global.dataLayer || [];

  function gtag() {
    global.dataLayer.push(arguments);
  }
  if (typeof global.gtag !== 'function') {
    global.gtag = gtag;
  }

  // 1. Padrao inicial Google Consent Mode v2 (negado para opcionais ate aceite)
  global.gtag('consent', 'default', {
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied',
    analytics_storage: 'denied',
    functionality_storage: 'granted',
    security_storage: 'granted',
    wait_for_update: 500
  });

  function readSavedConsent() {
    try {
      const raw = global.localStorage.getItem(STORAGE_KEY);
      if (!raw) return null;
      const parsed = JSON.parse(raw);
      if (
        parsed &&
        typeof parsed.analytics === 'boolean' &&
        typeof parsed.marketing === 'boolean'
      ) {
        return {
          essential: true,
          analytics: parsed.analytics,
          marketing: parsed.marketing,
          updatedAt: parsed.updatedAt || ''
        };
      }
      return null;
    } catch (_e) {
      return null;
    }
  }

  function applyGoogleConsent(state) {
    global.gtag('consent', 'update', {
      analytics_storage: state.analytics ? 'granted' : 'denied',
      ad_storage: state.marketing ? 'granted' : 'denied',
      ad_user_data: state.marketing ? 'granted' : 'denied',
      ad_personalization: state.marketing ? 'granted' : 'denied',
      functionality_storage: 'granted',
      security_storage: 'granted'
    });
  }

  let currentState = readSavedConsent() || {
    essential: true,
    analytics: false,
    marketing: false,
    decided: false
  };

  if (readSavedConsent()) {
    currentState.decided = true;
    applyGoogleConsent(currentState);
  }

  function dispatchConsentEvent() {
    global.dispatchEvent(
      new CustomEvent('leomotors:consent-updated', {
        detail: Object.assign({}, currentState)
      })
    );
  }

  function saveConsent(analytics, marketing) {
    currentState = {
      essential: true,
      analytics: Boolean(analytics),
      marketing: Boolean(marketing),
      decided: true,
      updatedAt: new Date().toISOString()
    };
    try {
      global.localStorage.setItem(STORAGE_KEY, JSON.stringify(currentState));
    } catch (_e) {
      // Ignora erro de localStorage em ambiente restrito
    }
    applyGoogleConsent(currentState);
    dispatchConsentEvent();
    hideBanner();
    closePreferencesModal();
  }

  function getRootPrefix() {
    if (global.LeoMotorsConfig && typeof global.LeoMotorsConfig.getRootPrefix === 'function') {
      return global.LeoMotorsConfig.getRootPrefix();
    }
    return './';
  }

  let bannerEl = null;
  let modalEl = null;

  function hideBanner() {
    if (bannerEl) bannerEl.classList.remove('open');
  }

  function showBanner() {
    if (bannerEl) bannerEl.classList.add('open');
  }

  function openPreferencesModal() {
    if (!modalEl) buildPreferencesModal();
    const analyticsInput = modalEl.querySelector('#consentAnalyticsToggle');
    const marketingInput = modalEl.querySelector('#consentMarketingToggle');
    if (analyticsInput) analyticsInput.checked = Boolean(currentState.analytics);
    if (marketingInput) marketingInput.checked = Boolean(currentState.marketing);
    modalEl.classList.add('open');
    modalEl.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
  }

  function closePreferencesModal() {
    if (!modalEl) return;
    modalEl.classList.remove('open');
    modalEl.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }

  function buildBanner() {
    const root = getRootPrefix();
    bannerEl = document.createElement('aside');
    bannerEl.className = 'consent-banner';
    bannerEl.id = 'consentBanner';
    bannerEl.setAttribute('role', 'dialog');
    bannerEl.setAttribute('aria-label', 'Preferências de privacidade e cookies');
    bannerEl.innerHTML =
      '<div class="consent-banner-inner">' +
      '  <div class="consent-banner-copy">' +
      '    <strong>Sua privacidade na Leo Motors</strong>' +
      '    <p>Utilizamos recursos essenciais para o funcionamento do site e, somente com sua autorização, ferramentas opcionais de análise e medição de campanhas. Consulte nossa ' +
      '      <a href="' + root + 'privacidade/">Política de Privacidade</a> e ' +
      '      <a href="' + root + 'cookies/">Política de Cookies</a>.' +
      '    </p>' +
      '  </div>' +
      '  <div class="consent-banner-actions">' +
      '    <button type="button" class="btn btn-outline-light btn-sm" id="consentRejectBtn">Recusar opcionais</button>' +
      '    <button type="button" class="btn btn-outline-light btn-sm" id="consentCustomizeBtn">Personalizar</button>' +
      '    <button type="button" class="btn btn-whatsapp btn-sm" id="consentAcceptBtn">Aceitar todos</button>' +
      '  </div>' +
      '</div>';

    document.body.appendChild(bannerEl);

    bannerEl.querySelector('#consentRejectBtn').addEventListener('click', function () {
      saveConsent(false, false);
    });
    bannerEl.querySelector('#consentAcceptBtn').addEventListener('click', function () {
      saveConsent(true, true);
    });
    bannerEl.querySelector('#consentCustomizeBtn').addEventListener('click', function () {
      openPreferencesModal();
    });
  }

  function buildPreferencesModal() {
    const root = getRootPrefix();
    modalEl = document.createElement('div');
    modalEl.className = 'modal-backdrop consent-modal-backdrop';
    modalEl.id = 'consentModal';
    modalEl.setAttribute('role', 'dialog');
    modalEl.setAttribute('aria-modal', 'true');
    modalEl.setAttribute('aria-hidden', 'true');
    modalEl.setAttribute('aria-labelledby', 'consentModalTitle');

    modalEl.innerHTML =
      '<div class="modal-dialog consent-modal-dialog">' +
      '  <button type="button" class="modal-close" id="consentModalClose" aria-label="Fechar preferências">' +
      '    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true">' +
      '      <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />' +
      '    </svg>' +
      '  </button>' +
      '  <h3 id="consentModalTitle" class="consent-modal-title">Preferências de Cookies</h3>' +
      '  <p class="consent-modal-desc">Escolha quais categorias opcionais deseja autorizar. Nenhuma categoria opcional vem marcada por padrão e você pode alterar sua escolha a qualquer momento.</p>' +
      '  <div class="consent-options">' +
      '    <div class="consent-option">' +
      '      <div>' +
      '        <strong>Estritamente necessários</strong>' +
      '        <p>Indispensáveis para navegação, segurança e registro da sua própria escolha de privacidade.</p>' +
      '      </div>' +
      '      <span class="consent-always-on">Sempre ativo</span>' +
      '    </div>' +
      '    <label class="consent-option consent-option-toggle" for="consentAnalyticsToggle">' +
      '      <div>' +
      '        <strong>Análise e desempenho (GA4 / GTM)</strong>' +
      '        <p>Ajuda a entender quais serviços e páginas são mais úteis, sem coletar mensagens privadas ou dados pessoais digitados.</p>' +
      '      </div>' +
      '      <input type="checkbox" id="consentAnalyticsToggle" class="consent-checkbox" />' +
      '    </label>' +
      '    <label class="consent-option consent-option-toggle" for="consentMarketingToggle">' +
      '      <div>' +
      '        <strong>Publicidade e medição de campanhas (Google Ads / Meta)</strong>' +
      '        <p>Permite medir o desempenho de anúncios e campanhas no Google, Instagram e Facebook.</p>' +
      '      </div>' +
      '      <input type="checkbox" id="consentMarketingToggle" class="consent-checkbox" />' +
      '    </label>' +
      '  </div>' +
      '  <p class="consent-modal-links">Saiba mais em <a href="' + root + 'privacidade/">Política de Privacidade</a> e <a href="' + root + 'cookies/">Política de Cookies</a>.</p>' +
      '  <div class="consent-modal-actions">' +
      '    <button type="button" class="btn btn-outline-light btn-sm" id="consentModalReject">Recusar opcionais</button>' +
      '    <button type="button" class="btn btn-outline-light btn-sm" id="consentModalSave">Salvar escolhas</button>' +
      '    <button type="button" class="btn btn-whatsapp btn-sm" id="consentModalAccept">Aceitar todos</button>' +
      '  </div>' +
      '</div>';

    document.body.appendChild(modalEl);

    modalEl.addEventListener('click', function (e) {
      if (e.target === modalEl) closePreferencesModal();
    });
    modalEl.querySelector('#consentModalClose').addEventListener('click', closePreferencesModal);
    modalEl.querySelector('#consentModalReject').addEventListener('click', function () {
      saveConsent(false, false);
    });
    modalEl.querySelector('#consentModalAccept').addEventListener('click', function () {
      saveConsent(true, true);
    });
    modalEl.querySelector('#consentModalSave').addEventListener('click', function () {
      const a = modalEl.querySelector('#consentAnalyticsToggle').checked;
      const m = modalEl.querySelector('#consentMarketingToggle').checked;
      saveConsent(a, m);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && modalEl && modalEl.classList.contains('open')) {
        closePreferencesModal();
      }
    });
  }

  function initConsentUI() {
    buildBanner();
    if (!currentState.decided) {
      showBanner();
    }

    document.querySelectorAll('[data-open-consent]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        openPreferencesModal();
      });
    });

    dispatchConsentEvent();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initConsentUI);
  } else {
    initConsentUI();
  }

  global.LeoMotorsConsent = {
    getState: function () {
      return Object.assign({}, currentState);
    },
    openPreferences: openPreferencesModal,
    saveConsent: saveConsent
  };
})(window);
