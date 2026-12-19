/* ==========================================================================
   LEOMOTORS - Interações do Site Institucional e Manual da Marca
   ========================================================================== */

(function () {
  'use strict';

  const WHATSAPP_NUMBER = '5561984122993';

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
    return `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(text)}`;
  }

  // --------------------------------------------------------------------------
  // 1. Header Transparente -> Sólido no Scroll & Mobile Drawer
  // --------------------------------------------------------------------------
  const siteHeader = document.getElementById('siteHeader');
  if (siteHeader) {
    const onScrollHeader = () => {
      siteHeader.classList.toggle('scrolled', window.scrollY > 40);
    };
    window.addEventListener('scroll', onScrollHeader, { passive: true });
    onScrollHeader();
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
  // 2. Modal Enxuto dos 6 Serviços
  // --------------------------------------------------------------------------
  const SERVICE_MODAL_DATA = {
    'oleo-cambio': {
      img: 'assets/photos/services/01-oleo-cambio.jpg',
      badge: 'Motor & Câmbio',
      title: 'Óleo de Motor & Câmbio',
      desc: 'Lubrificantes sintéticos e semissintéticos de ponta (Mobil, Shell, Repsol) para evitar borra e garantir trocas suaves.',
      bullets: [
        'Troca de óleo do motor na especificação da montadora',
        'Troca de óleo de câmbio automático e manual',
        'Filtros de óleo, ar, combustível e cabine',
        'Revisão preventiva de fluidos e arrefecimento'
      ],
      ctaLabel: 'Orçar Troca de Óleo ou Câmbio',
      waTopic: 'Óleo de Motor e Câmbio'
    },
    'mecanica-scanner': {
      img: 'assets/photos/services/02-mecanica-scanner.jpg',
      badge: 'Nacionais e Importados',
      title: 'Mecânica Geral & Scanner',
      desc: 'Manutenção preventiva e corretiva completa com diagnóstico computadorizado para todas as marcas.',
      bullets: [
        'Diagnóstico eletrônico por Scanner multimarcas',
        'Regulagem de motores, injeção, velas e bicos',
        'Correia dentada, embreagem e arrefecimento',
        'Escapamento completo (catalisador, silencioso e ponteira)'
      ],
      ctaLabel: 'Orçar Mecânica ou Diagnóstico',
      waTopic: 'Mecânica Geral e Scanner'
    },
    'alinhamento-balanceamento': {
      img: 'assets/photos/services/03-alinhamento-balanceamento.jpg',
      badge: 'A cada 10.000 km',
      title: 'Alinhamento & Balanceamento',
      desc: 'Geometria exata conforme especificação de fábrica para dirigir sem vibrações e evitar desgaste irregular dos pneus.',
      bullets: [
        'Recomendado a cada 10.000 km ou na troca de pneus',
        'Ajuste de convergência, caster e camber',
        'Balanceamento contra trepidação no volante',
        'Mais estabilidade em curvas e economia de combustível'
      ],
      ctaLabel: 'Agendar Alinhamento e Balanceamento',
      waTopic: 'Alinhamento e Balanceamento'
    },
    'freios-suspensao': {
      img: 'assets/photos/services/04-freios-suspensao.jpg',
      badge: 'Segurança',
      title: 'Freios & Suspensão',
      desc: 'Revisão rigorosa de todo o sistema de frenagem e suspensão com peças de primeira linha.',
      bullets: [
        'Discos, pastilhas, tambores, pinças e fluido de freio',
        'Atenção a barulhos, pedal pulsando/cedendo ou luz no painel',
        'Amortecedores, molas, buchas, batentes, pivôs e terminais',
        'Marcas consagradas: Cofap, Monroe, TRW, Fremax e Fras-le'
      ],
      ctaLabel: 'Orçar Freios ou Suspensão',
      waTopic: 'Freios e Suspensão'
    },
    'ar-eletrica-vidros': {
      img: 'assets/photos/services/05-ar-eletrica-vidros.jpg',
      badge: 'Conforto & Visibilidade',
      title: 'Ar-Condicionado, Elétrica & Vidros',
      desc: 'Climatização limpa para sua saúde, elétrica confiável e recuperação de vidros mantendo a peça original.',
      bullets: [
        'Troca de filtro e higienização do ar a cada 7.000 km',
        'Polimento de para-brisa: até 90% de melhora e 70% de economia',
        'Sem remover o vidro nem perder o insulfilm (1h30 a 3h)',
        'Baterias (Heliar, Bosch, ACDelco), alternador e partida'
      ],
      ctaLabel: 'Orçar Ar-Condicionado, Elétrica ou Vidros',
      waTopic: 'Ar-Condicionado, Elétrica e Vidros'
    },
    'funilaria-pintura': {
      img: 'assets/photos/services/06-funilaria-pintura.jpg',
      badge: 'Acabamento & Estética',
      title: 'Funilaria, Pintura & Estética',
      desc: 'Recuperação de lataria, pintura com acerto de cor e polimento técnico para valorizar o seu carro.',
      bullets: [
        'Funilaria, lanternagem e alinhamento de lataria',
        'Pintura automotiva e recuperação de para-choques',
        'Martelinho de ouro e remoção de riscos superficiais',
        'Polimento técnico e revitalização de faróis (linha 3M)'
      ],
      ctaLabel: 'Orçar Funilaria ou Pintura',
      waTopic: 'Funilaria, Pintura e Estética'
    }
  };

  const serviceModal = document.getElementById('serviceModal');
  const modalImg = document.getElementById('modalImg');
  const modalBadge = document.getElementById('modalBadge');
  const modalTitle = document.getElementById('modalTitle');
  const modalDesc = document.getElementById('modalDesc');
  const modalBullets = document.getElementById('modalBullets');
  const modalWaBtn = document.getElementById('modalWaBtn');
  const modalWaLabel = document.getElementById('modalWaLabel');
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

      if (modalImg) {
        modalImg.src = data.img;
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
        modalWaBtn.href = buildWhatsAppUrl(
          `Olá LeoMotors! Vim pelo site e gostaria de solicitar um orçamento para: ${data.waTopic}.`
        );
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
  // 3. Lightbox da Galeria
  // --------------------------------------------------------------------------
  const lightboxModal = document.getElementById('lightboxModal');
  const lightboxImg = document.getElementById('lightboxImg');
  const lightboxCaption = document.getElementById('lightboxCaption');
  const lightboxClose = document.getElementById('lightboxClose');

  function closeLightbox() {
    if (!lightboxModal) return;
    lightboxModal.classList.remove('open');
    lightboxModal.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }

  document.querySelectorAll('.gallery-card').forEach((card) => {
    card.addEventListener('click', () => {
      if (!lightboxModal || !lightboxImg) return;
      lightboxImg.src = card.getAttribute('data-full') || '';
      lightboxImg.alt = card.getAttribute('data-caption') || 'Foto LeoMotors';
      if (lightboxCaption) {
        lightboxCaption.textContent = card.getAttribute('data-caption') || '';
      }
      lightboxModal.classList.add('open');
      lightboxModal.setAttribute('aria-hidden', 'false');
      document.body.style.overflow = 'hidden';
    });
  });

  if (lightboxClose) lightboxClose.addEventListener('click', closeLightbox);
  if (lightboxModal) {
    lightboxModal.addEventListener('click', (e) => {
      if (e.target === lightboxModal) closeLightbox();
    });
  }

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      closeServiceModal();
      closeLightbox();
      toggleDrawer(false);
    }
  });

  // --------------------------------------------------------------------------
  // 6. Formulário de Pré-Agendamento / Orçamento Rápido
  // --------------------------------------------------------------------------
  const quoteForm = document.getElementById('quoteForm');
  const copyQuoteBtn = document.getElementById('copyQuoteBtn');
  const formFeedback = document.getElementById('formFeedback');

  function buildQuoteMessage() {
    if (!quoteForm) return { ok: false, error: 'Formulário indisponível.' };
    const nome = quoteForm.nome.value.trim();
    const telefone = quoteForm.telefone.value.trim();
    const veiculo = quoteForm.veiculo.value.trim();
    const servico = quoteForm.servico.value.trim();
    const mensagem = quoteForm.mensagem.value.trim();

    if (!nome || !telefone || !veiculo || !servico) {
      return {
        ok: false,
        error: 'Preencha nome, telefone, veículo/ano e serviço desejado.'
      };
    }

    const lines = [
      'Olá LeoMotors! Vim pelo site (Formulário de Pré-Agendamento):',
      `• Nome: ${nome}`,
      `• Telefone: ${telefone}`,
      `• Veículo: ${veiculo}`,
      `• Serviço: ${servico}`
    ];
    if (mensagem) lines.push(`• Detalhes: ${mensagem}`);
    return { ok: true, text: lines.join('\n') };
  }

  function setFeedback(type, text) {
    if (!formFeedback) return;
    formFeedback.className = `form-feedback show ${type}`;
    formFeedback.textContent = text;
  }

  if (quoteForm) {
    quoteForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const res = buildQuoteMessage();
      if (!res.ok) {
        setFeedback('error', res.error);
        return;
      }
      setFeedback('success', 'Mensagem pronta! Abrindo o WhatsApp da LeoMotors...');
      window.open(buildWhatsAppUrl(res.text), '_blank', 'noopener,noreferrer');
    });

    if (copyQuoteBtn) {
      copyQuoteBtn.addEventListener('click', () => {
        const res = buildQuoteMessage();
        if (!res.ok) {
          setFeedback('error', res.error);
          return;
        }
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(res.text).then(() => {
            setFeedback('success', 'Mensagem copiada para a área de transferência!');
            showToast('Mensagem de orçamento copiada!');
          });
        } else {
          setFeedback('success', res.text);
        }
      });
    }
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
