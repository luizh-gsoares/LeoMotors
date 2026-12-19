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
  // 1. Mobile Drawer Navigation
  // --------------------------------------------------------------------------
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
  // 2. Painel Interativo de Serviços (6 Pilares com Fotos)
  // --------------------------------------------------------------------------
  const SERVICE_PILLARS = {
    'oleo-cambio': {
      img: 'assets/photos/services/01-oleo-cambio.jpg',
      imgAlt: 'Troca de óleo lubrificante em motor automotivo',
      badge: 'Proteção do motor e câmbio',
      title: 'Óleo de Motor, Câmbio & Revisão',
      desc: 'Um motor em alta rotação circula o óleo do cárter várias vezes por minuto para retirar calor e evitar borra. Trabalhamos com lubrificantes sintéticos e semissintéticos de ponta (Mobil, Shell, Repsol) e troca completa de óleo de câmbio automático e manual.',
      tags: ['Óleo de Motor', 'Óleo de Câmbio Automático', 'Filtros Completos', 'Revisão Pré-Viagem', 'Fluidos & Aditivos'],
      bullets: [
        'Troca de óleo de motor com especificação exata da montadora (evita oxidação e borra)',
        'Troca de óleo de câmbio automático e manual para trocas suaves e maior vida útil',
        'Substituição de filtros de óleo, ar, combustível e cabine (Fram, ACDelco, Bosch)',
        'Revisão preventiva de fluidos de freio, direção hidráulica, arrefecimento e correias'
      ],
      ctaLabel: 'Orçar Troca de Óleo ou Revisão',
      waTopic: 'Óleo de Motor, Câmbio e Revisão'
    },
    'mecanica-scanner': {
      img: 'assets/photos/services/02-mecanica-scanner.jpg',
      imgAlt: 'Equipe LeoMotors realizando manutenção mecânica em veículo elevado',
      badge: 'Nacionais e importados',
      title: 'Mecânica Geral, Motor & Scanner',
      desc: 'Manutenção preventiva e corretiva para veículos nacionais e importados com diagnóstico por Scanner computadorizado, regulagem eletrônica de motores, correias, embreagem, arrefecimento e sistema completo de escapamento.',
      tags: ['Diagnóstico Scanner', 'Regulagem de Motor', 'Injeção Eletrônica', 'Escapamento', 'Embreagem & Correias'],
      bullets: [
        'Leitura eletrônica por Scanner para todas as marcas nacionais e importadas',
        'Regulagem de motores, injeção eletrônica, sensores, velas de ignição e limpeza de bicos',
        'Troca de correia dentada, kit embreagem e manutenção completa de arrefecimento/radiador',
        'Manutenção de escapamentos (coletor, catalisador, intermediário, silencioso e ponteira)'
      ],
      ctaLabel: 'Orçar Mecânica e Diagnóstico',
      waTopic: 'Mecânica Geral, Motor e Scanner'
    },
    'alinhamento-balanceamento': {
      img: 'assets/photos/services/03-alinhamento-balanceamento.jpg',
      imgAlt: 'Rampa de alinhamento de precisão da LeoMotors',
      badge: 'A cada 10.000 km',
      title: 'Alinhamento & Balanceamento',
      desc: 'Ajuste preciso de convergência, caster e camber segundo as medidas originais de cada fabricante, combinado ao balanceamento do conjunto pneu-roda para rodar sem vibrações e economizar pneus e combustível.',
      tags: ['Alinhamento', 'Balanceamento', 'Caster & Camber', 'Rodízio de Pneus', 'Troca de Pneus'],
      bullets: [
        'Recomendado a cada 10.000 km, na troca de pneus ou se o carro puxar para os lados',
        'Correção precisa de convergência/divergência e conferência de caster e camber',
        'Balanceamento contra trepidação no volante e desgaste irregular da banda de rodagem',
        'Mais estabilidade em curvas, aderência em frenagens e menor consumo'
      ],
      ctaLabel: 'Agendar Alinhamento e Balanceamento',
      waTopic: 'Alinhamento e Balanceamento'
    },
    'freios-suspensao': {
      img: 'assets/photos/services/04-freios-suspensao.jpg',
      imgAlt: 'Conjunto de disco de freio ventilado e suspensão automotiva',
      badge: 'Segurança e estabilidade',
      title: 'Sistema de Freios & Suspensão',
      desc: 'Vistoria rigorosa e reparo de todo o conjunto de frenagem (fricção e sistema hidráulico) e suspensão, preservando a estabilidade original do automóvel nas vias de Brasília.',
      tags: ['Discos & Pastilhas', 'Fluido de Freio', 'Amortecedores & Molas', 'Buchas & Pivôs', 'Terminais'],
      bullets: [
        'Discos, pastilhas, tambores, lonas, pinças, cilindro mestre, servo de freio e fluido',
        'Revisão imediata ao ouvir assovios, pedal pulsando/cedendo, vazamentos ou luz no painel',
        'Amortecedores, molas, barras estabilizadoras, braços de apoio, buchas, batentes e pivôs',
        'Componentes de primeira linha: Cofap, Monroe, TRW, Fremax, Fras-le, Cobreq e Axios'
      ],
      ctaLabel: 'Orçar Freios e Suspensão',
      waTopic: 'Sistema de Freios e Suspensão'
    },
    'ar-eletrica-vidros': {
      img: 'assets/photos/services/05-ar-eletrica-vidros.jpg',
      imgAlt: 'Painel de controle de ar-condicionado automotivo',
      badge: 'Conforto, elétrica e visibilidade',
      title: 'Ar-Condicionado, Elétrica & Vidros',
      desc: 'Instalação, manutenção e higienização de ar-condicionado (passeio, utilitários e pesados), parte elétrica/baterias e polimento técnico de para-brisas com até 90% de melhora na transparência.',
      tags: ['Ar-Condicionado', 'Higienização 7.000 km', 'Polimento de Para-brisa', 'Baterias', 'Elétrica Geral'],
      bullets: [
        'Troca de filtro de cabine e higienização dos dutos a cada 7.000 km (saúde e ar puro)',
        'Polimento de para-brisa e vidros com economia de até 70% em relação à troca',
        'Mantém o vidro original e o insulfilm sem precisar remover a peça (serviço em 1h30 a 3h)',
        'Teste e troca de baterias (Heliar, Bosch, ACDelco), alternador, partida e iluminação'
      ],
      ctaLabel: 'Orçar Ar-Condicionado, Elétrica ou Vidros',
      waTopic: 'Ar-Condicionado, Elétrica e Vidros'
    },
    'funilaria-pintura': {
      img: 'assets/photos/services/06-funilaria-pintura.jpg',
      imgAlt: 'Técnico realizando polimento automotivo na oficina LeoMotors',
      badge: 'Acabamento e estética',
      title: 'Funilaria, Pintura & Estética',
      desc: 'Serviços completos de funilaria, lanternagem, pintura automotiva com acerto preciso de cor e polimento técnico para devolver a aparência original e valorizar o seu veículo.',
      tags: ['Funilaria & Lanternagem', 'Pintura Automotiva', 'Retoques & Para-choques', 'Martelinho', 'Polimento Técnico'],
      bullets: [
        'Reparo de amassados, recuperação de para-choques e alinhamento de lataria',
        'Pintura automotiva com fidelidade de tonalidade e acabamento uniforme',
        'Polimento técnico de pintura para remoção de riscos superficiais e brilho renovado',
        'Revitalização de faróis e estética automotiva com produtos 3M'
      ],
      ctaLabel: 'Orçar Funilaria ou Pintura',
      waTopic: 'Funilaria, Pintura e Estética'
    }
  };

  const serviceTabs = Array.from(document.querySelectorAll('.service-tab'));
  const svcImg = document.getElementById('svcImg');
  const svcBadge = document.getElementById('svcBadge');
  const svcTitle = document.getElementById('svcTitle');
  const svcDesc = document.getElementById('svcDesc');
  const svcTags = document.getElementById('svcTags');
  const svcList = document.getElementById('svcList');
  const svcWaBtn = document.getElementById('svcWaBtn');
  const svcWaLabel = document.getElementById('svcWaLabel');

  function selectServicePillar(key) {
    const data = SERVICE_PILLARS[key];
    if (!data || !svcTitle) return;

    serviceTabs.forEach((tab) => {
      const active = tab.getAttribute('data-pillar') === key;
      tab.classList.toggle('active', active);
      tab.setAttribute('aria-selected', String(active));
    });

    if (svcImg) {
      svcImg.src = data.img;
      svcImg.alt = data.imgAlt;
    }
    svcBadge.textContent = data.badge;
    svcTitle.textContent = data.title;
    svcDesc.textContent = data.desc;
    if (svcTags) {
      svcTags.innerHTML = data.tags.map((t) => `<span>${t}</span>`).join('');
    }
    svcList.innerHTML = data.bullets.map((item) => `<li>${item}</li>`).join('');
    if (svcWaLabel) svcWaLabel.textContent = data.ctaLabel;
    if (svcWaBtn) {
      svcWaBtn.href = buildWhatsAppUrl(
        `Olá LeoMotors! Vim pelo site e gostaria de solicitar um orçamento para: ${data.waTopic}.`
      );
    }
  }

  const servicePanel = document.getElementById('servicePanel');

  serviceTabs.forEach((tab, idx) => {
    tab.addEventListener('click', () => {
      selectServicePillar(tab.getAttribute('data-pillar'));
      if (window.innerWidth <= 920 && servicePanel) {
        servicePanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      }
    });
    tab.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown' || e.key === 'ArrowRight') {
        e.preventDefault();
        const next = serviceTabs[(idx + 1) % serviceTabs.length];
        next.focus();
        selectServicePillar(next.getAttribute('data-pillar'));
      } else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') {
        e.preventDefault();
        const prev = serviceTabs[(idx - 1 + serviceTabs.length) % serviceTabs.length];
        prev.focus();
        selectServicePillar(prev.getAttribute('data-pillar'));
      }
    });
  });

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
