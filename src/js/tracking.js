/* ==========================================================================
   LEOMOTORS - Camada de Rastreamento (dataLayer, GTM, GA4 e Meta Pixel)
   - Nunca carrega scripts sem ID configurado e sem consentimento aplicavel.
   - Nunca envia dados pessoais (PII) em eventos de analytics.
   - Evita scripts e eventos duplicados.
   ========================================================================== */

(function (global) {
  'use strict';

  global.dataLayer = global.dataLayer || [];

  const PII_BLOCKLIST = [
    'name',
    'nome',
    'phone',
    'telefone',
    'whatsapp',
    'email',
    'message',
    'mensagem',
    'cpf',
    'cnpj',
    'address',
    'endereco'
  ];

  let gtmLoaded = false;
  let ga4Loaded = false;
  let pixelLoaded = false;
  let serviceViewSent = false;
  let metaViewContentSent = false;
  let lastClickSig = '';
  let lastClickAt = 0;
  const startedForms = new Set();

  function getConfig() {
    return global.LeoMotorsConfig && global.LeoMotorsConfig.integrations
      ? global.LeoMotorsConfig.integrations
      : { gtmId: '', ga4Id: '', metaPixelId: '', googleAdsId: '' };
  }

  function getConsentState() {
    if (global.LeoMotorsConsent && typeof global.LeoMotorsConsent.getState === 'function') {
      return global.LeoMotorsConsent.getState();
    }
    return { essential: true, analytics: false, marketing: false };
  }

  function sanitizeParams(raw) {
    const out = {};
    if (!raw || typeof raw !== 'object') return out;
    Object.keys(raw).forEach(function (key) {
      const lower = key.toLowerCase();
      if (PII_BLOCKLIST.indexOf(lower) !== -1) return;
      const val = raw[key];
      if (val === undefined || val === null || val === '') return;
      if (typeof val === 'string' || typeof val === 'number' || typeof val === 'boolean') {
        out[key] = typeof val === 'string' ? val.slice(0, 120) : val;
      }
    });
    return out;
  }

  function getUtmPayload(consent) {
    if (!consent || (!consent.analytics && !consent.marketing)) return {};
    if (!global.LeoMotorsUTM || typeof global.LeoMotorsUTM.getAttribution !== 'function') return {};
    const utm = global.LeoMotorsUTM.getAttribution();
    const out = {};
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'].forEach(function (k) {
      if (utm[k]) out[k] = utm[k];
    });
    return out;
  }

  function loadGtm(gtmId) {
    if (gtmLoaded || !gtmId) return;
    gtmLoaded = true;
    global.dataLayer.push({ 'gtm.start': new Date().getTime(), event: 'gtm.js' });
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtm.js?id=' + encodeURIComponent(gtmId);
    document.head.appendChild(script);
  }

  function loadStandaloneGa4(ga4Id) {
    if (ga4Loaded || !ga4Id) return;
    ga4Loaded = true;
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(ga4Id);
    document.head.appendChild(script);
    global.gtag('js', new Date());
    global.gtag('config', ga4Id, { anonymize_ip: true });
  }

  function loadMetaPixel(pixelId) {
    if (pixelLoaded || !pixelId) return;
    pixelLoaded = true;
    if (!global.fbq) {
      const n = (global.fbq = function () {
        if (n.callMethod) {
          n.callMethod.apply(n, arguments);
        } else {
          n.queue.push(arguments);
        }
      });
      if (!global._fbq) global._fbq = n;
      n.push = n;
      n.loaded = true;
      n.version = '2.0';
      n.queue = [];
      const script = document.createElement('script');
      script.async = true;
      script.src = 'https://connect.facebook.net/en_US/fbevents.js';
      document.head.appendChild(script);
    }
    global.fbq('consent', 'grant');
    global.fbq('init', pixelId);
    global.fbq('track', 'PageView');
  }

  function bootIntegrations(consent) {
    const ids = getConfig();
    if (!consent) return;

    if (ids.gtmId && (consent.analytics || consent.marketing)) {
      loadGtm(ids.gtmId);
    } else if (!ids.gtmId && ids.ga4Id && consent.analytics) {
      loadStandaloneGa4(ids.ga4Id);
    }

    if (ids.metaPixelId) {
      if (consent.marketing) {
        if (!pixelLoaded) {
          loadMetaPixel(ids.metaPixelId);
        } else if (typeof global.fbq === 'function') {
          global.fbq('consent', 'grant');
        }
        const pageService = document.body ? document.body.getAttribute('data-service-slug') : '';
        if (pageService && !metaViewContentSent) {
          metaViewContentSent = true;
          fireMetaEvent('ViewContent', {
            content_name: pageService,
            content_category: 'servicos_automotivos'
          });
        }
      } else if (pixelLoaded && typeof global.fbq === 'function') {
        global.fbq('consent', 'revoke');
      }
    }
  }

  function fireMetaEvent(metaEventName, params) {
    const consent = getConsentState();
    const ids = getConfig();
    if (!consent.marketing || !ids.metaPixelId || typeof global.fbq !== 'function') return;
    global.fbq('track', metaEventName, sanitizeParams(params));
  }

  function trackEvent(eventName, params) {
    const consent = getConsentState();
    const pageType = document.body ? document.body.getAttribute('data-page-type') || 'page' : 'page';
    const basePayload = Object.assign(
      {
        event: eventName,
        page_path: global.location.pathname,
        page_type: pageType
      },
      getUtmPayload(consent),
      sanitizeParams(params)
    );

    global.dataLayer.push(basePayload);

    if (eventName === 'service_view') {
      if (!metaViewContentSent || basePayload.view_source === 'home_modal') {
        const consentNow = getConsentState();
        if (consentNow.marketing && getConfig().metaPixelId) {
          if (basePayload.view_source !== 'home_modal') metaViewContentSent = true;
          fireMetaEvent('ViewContent', {
            content_name: basePayload.service_name || '',
            content_category: 'servicos_automotivos'
          });
        }
      }
    } else if (eventName === 'whatsapp_click' || eventName === 'phone_click') {
      fireMetaEvent('Contact', {
        content_name: basePayload.service_name || pageType
      });
    } else if (eventName === 'quote_request') {
      fireMetaEvent('Lead', {
        content_name: basePayload.service_name || 'orcamento_geral'
      });
    }
  }

  function inferButtonLocation(el) {
    const explicit =
      el.getAttribute('data-track-location') ||
      el.getAttribute('data-track-wa') ||
      el.getAttribute('data-track-phone') ||
      el.getAttribute('data-track-maps');
    if (explicit && explicit !== 'true') return explicit;
    if (el.closest('header')) return 'header';
    if (el.closest('.mobile-sticky-bar')) return 'mobile_bar';
    if (el.closest('.whatsapp-fab') || el.classList.contains('whatsapp-fab')) return 'floating_fab';
    if (el.closest('.hero, .page-hero')) return 'hero';
    if (el.closest('.modal-dialog')) return 'service_modal';
    if (el.closest('#avaliacoes')) return 'reviews';
    if (el.closest('#contato')) return 'contact';
    if (el.closest('footer')) return 'footer';
    return 'page_body';
  }

  function isDuplicateClick(sig) {
    const now = Date.now();
    if (sig === lastClickSig && now - lastClickAt < 600) return true;
    lastClickSig = sig;
    lastClickAt = now;
    return false;
  }

  function bindAutoEvents() {
    // Dispara service_view em paginas dedicadas de servico ou campanha
    const pageService = document.body ? document.body.getAttribute('data-service-slug') : '';
    if (pageService && !serviceViewSent) {
      serviceViewSent = true;
      trackEvent('service_view', {
        service_name: pageService,
        view_source: 'service_page'
      });
    }

    // Delegacao de cliques em WhatsApp, Telefone e Mapas
    document.addEventListener('click', function (e) {
      const link = e.target && e.target.closest ? e.target.closest('a') : null;
      if (!link) return;
      const href = link.getAttribute('href') || '';
      const location = inferButtonLocation(link);
      const serviceName =
        link.getAttribute('data-service-name') ||
        (document.body ? document.body.getAttribute('data-service-slug') : '') ||
        '';

      if (href.indexOf('wa.me/') !== -1) {
        const waMsg = link.getAttribute('data-wa-message');
        if (waMsg && global.LeoMotorsConfig) {
          link.setAttribute('href', global.LeoMotorsConfig.buildWhatsAppUrl(waMsg));
        }
        const sig = 'wa:' + location + ':' + (serviceName || 'geral');
        if (isDuplicateClick(sig)) return;
        trackEvent('whatsapp_click', {
          service_name: serviceName || 'geral',
          button_location: location,
          button_type: 'whatsapp'
        });
      } else if (href.indexOf('tel:') === 0) {
        const sig = 'tel:' + location + ':' + (serviceName || 'geral');
        if (isDuplicateClick(sig)) return;
        trackEvent('phone_click', {
          service_name: serviceName || 'geral',
          button_location: location,
          button_type: 'phone'
        });
      } else if (href.indexOf('google.com/maps') !== -1 || href.indexOf('waze.com') !== -1) {
        const provider = href.indexOf('waze.com') !== -1 ? 'waze' : 'google_maps';
        const sig = 'maps:' + provider + ':' + location;
        if (isDuplicateClick(sig)) return;
        trackEvent('maps_click', {
          map_provider: provider,
          button_location: location,
          button_type: 'route'
        });
      }
    });

    // Interacoes com FAQ (<details class="faq-item">)
    document.querySelectorAll('details.faq-item').forEach(function (item, idx) {
      item.addEventListener('toggle', function () {
        if (!item.open) return;
        const summary = item.querySelector('summary');
        const faqTopic =
          item.getAttribute('data-faq-id') ||
          (summary ? summary.textContent.trim().slice(0, 80) : 'faq_' + (idx + 1));
        trackEvent('faq_interaction', {
          faq_topic: faqTopic,
          service_name: (document.body ? document.body.getAttribute('data-service-slug') : '') || 'geral'
        });
      });
    });
  }

  global.addEventListener('leomotors:consent-updated', function (ev) {
    bootIntegrations(ev && ev.detail ? ev.detail : getConsentState());
  });

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      bindAutoEvents();
      bootIntegrations(getConsentState());
    });
  } else {
    bindAutoEvents();
    bootIntegrations(getConsentState());
  }

  global.LeoMotorsTracking = {
    trackEvent: trackEvent,
    trackFormStart: function (formId) {
      const key = formId || 'quoteForm';
      if (startedForms.has(key)) return;
      startedForms.add(key);
      trackEvent('form_start', {
        form_id: key,
        service_name: (document.body ? document.body.getAttribute('data-service-slug') : '') || 'geral'
      });
    },
    trackFormSubmit: function (details) {
      const safe = {
        form_id: (details && details.formId) || 'quoteForm',
        service_name: (details && details.serviceName) || 'geral',
        has_vehicle_info: Boolean(details && details.hasVehicleInfo),
        button_location: (details && details.formLocation) || 'contact_form'
      };
      trackEvent('form_submit', safe);
      trackEvent('quote_request', safe);
    }
  };
})(window);
