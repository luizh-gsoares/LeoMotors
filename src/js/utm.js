/* ==========================================================================
   LEOMOTORS - Captura e Atribuicao de Parametros UTM (Compativel com LGPD)
   Captura utm_source, utm_medium, utm_campaign, utm_content, utm_term, gclid, fbclid.
   Persiste em sessionStorage somente mediante consentimento de analise ou marketing.
   ========================================================================== */

(function (global) {
  'use strict';

  const STORAGE_KEY = 'leomotors_utm_v1';
  const ALLOWED_KEYS = [
    'utm_source',
    'utm_medium',
    'utm_campaign',
    'utm_content',
    'utm_term',
    'gclid',
    'fbclid'
  ];

  let memoryAttribution = {};

  function sanitizeValue(val) {
    if (typeof val !== 'string') return '';
    return val
      .trim()
      .replace(/[^\w.\-\/+ ]/g, '')
      .slice(0, 80);
  }

  function readFromUrl() {
    const found = {};
    if (typeof URLSearchParams === 'undefined') return found;
    const params = new URLSearchParams(global.location.search || '');
    ALLOWED_KEYS.forEach((key) => {
      const clean = sanitizeValue(params.get(key) || '');
      if (clean) found[key] = clean;
    });
    return found;
  }

  function readFromSession() {
    try {
      const raw = global.sessionStorage.getItem(STORAGE_KEY);
      if (!raw) return {};
      const parsed = JSON.parse(raw);
      const clean = {};
      ALLOWED_KEYS.forEach((key) => {
        if (parsed && typeof parsed[key] === 'string') {
          const v = sanitizeValue(parsed[key]);
          if (v) clean[key] = v;
        }
      });
      return clean;
    } catch (_e) {
      return {};
    }
  }

  function saveToSession(data) {
    try {
      if (Object.keys(data).length > 0) {
        global.sessionStorage.setItem(STORAGE_KEY, JSON.stringify(data));
      }
    } catch (_e) {
      // Storage indisponivel em modo privado restrito
    }
  }

  function clearSession() {
    try {
      global.sessionStorage.removeItem(STORAGE_KEY);
    } catch (_e) {
      // Ignora erro de storage
    }
  }

  function hasStorageConsent(state) {
    return Boolean(state && (state.analytics || state.marketing));
  }

  // Captura inicial em memoria (sem gravar storage antes do consentimento)
  memoryAttribution = readFromUrl();

  function syncWithConsent(state) {
    if (hasStorageConsent(state)) {
      const stored = readFromSession();
      const fromUrl = readFromUrl();
      memoryAttribution = Object.assign({}, stored, memoryAttribution, fromUrl);
      saveToSession(memoryAttribution);
    } else if (state && state.decided) {
      clearSession();
      memoryAttribution = {};
    } else {
      clearSession();
      memoryAttribution = readFromUrl();
    }
  }

  global.addEventListener('leomotors:consent-updated', function (ev) {
    syncWithConsent(ev && ev.detail ? ev.detail : null);
  });

  global.LeoMotorsUTM = {
    getAttribution: function () {
      return Object.assign({}, memoryAttribution);
    },
    getCampaignRef: function () {
      const src = memoryAttribution.utm_source || '';
      const camp = memoryAttribution.utm_campaign || '';
      if (src && camp) return 'Campanha: ' + src + '/' + camp;
      if (camp) return 'Campanha: ' + camp;
      if (src) return 'Origem: ' + src;
      return '';
    },
    syncWithConsent: syncWithConsent
  };
})(window);
