/* ==========================================================================
   LEOMOTORS - Configuracao Centralizada (Negocio, Servicos e Integracoes)
   Fonte unica de verdade para telefone, endereco, rotas e IDs de marketing.
   ========================================================================== */

(function (global) {
  'use strict';

  const config = {
    // Atualize para 'https://leomotors.com.br' quando migrar o dominio definitivo
    siteBaseUrl: 'https://luizh-gsoares.github.io/LeoMotors',

    // IDs de integracoes externas (preencher apenas com credenciais reais do proprietario)
    integrations: {
      gtmId: '',
      ga4Id: '',
      metaPixelId: '',
      googleAdsId: ''
    },

    // Dados comerciais verificados da Leo Motors
    business: {
      name: 'Leo Motors - Centro Automotivo',
      shortName: 'LEOMOTORS',
      legalName: 'Leo Motors Ltda.',
      cnpj: '05.118.017/0001-61',
      foundedYear: 1998,
      phoneE164: '+5561984122993',
      phoneWa: '5561984122993',
      phoneDisplay: '(61) 98412-2993',
      address: 'SIA Trecho 14, Lote 05 (estacionamento da Havan), Brasília - DF, CEP 71200-100',
      addressShort: 'SIA Trecho 14, Lote 05 (estacionamento da Havan), Brasília - DF',
      city: 'Brasília',
      state: 'DF',
      postalCode: '71200-100',
      hours: 'Segunda a Sexta, das 08h às 18h',
      hoursClosed: 'Sábados e domingos: fechado',
      coords: {
        lat: -15.7901933,
        lng: -47.9454933
      },
      googleMapsUrl:
        'https://www.google.com/maps/place/Leo+Motors+Nacionais+e+Importados/@-15.7901933,-47.9454933,17z/data=!3m1!4b1!4m6!3m5!1s0x935a3053cc12a759:0x2142bc7594135c62!8m2!3d-15.7901933!4d-47.9454933!16s%2Fg%2F11b6hqw8qw',
      wazeUrl: 'https://waze.com/ul?ll=-15.7901933,-47.9454933&navigate=yes',
      instagramUrl: 'https://www.instagram.com/leomotors.df/'
    },

    // Catalogo unificado dos 9 servicos (usado na Home, modais e tracking)
    services: {
      'oleo-cambio': {
        slug: 'troca-de-oleo',
        pagePath: 'servicos/troca-de-oleo/',
        img: 'assets/photos/services/01-oleo-cambio.jpg',
        webp: 'assets/photos/services/01-oleo-cambio.webp',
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
        waMessage:
          'Olá! Acessei o site da Leo Motors e gostaria de informações sobre troca de óleo de motor e câmbio.'
      },
      'mecanica-scanner': {
        slug: 'mecanica-geral',
        pagePath: 'servicos/mecanica-geral/',
        img: 'assets/photos/services/02-mecanica-scanner.jpg',
        webp: 'assets/photos/services/02-mecanica-scanner.webp',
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
        waMessage:
          'Olá! Acessei o site da Leo Motors e gostaria de informações sobre mecânica geral e diagnóstico por scanner.'
      },
      'alinhamento-balanceamento': {
        slug: 'alinhamento-balanceamento',
        pagePath: 'servicos/alinhamento-balanceamento/',
        img: 'assets/photos/services/03-alinhamento-balanceamento.jpg',
        webp: 'assets/photos/services/03-alinhamento-balanceamento.webp',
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
        waMessage:
          'Olá! Acessei o site da Leo Motors e gostaria de informações sobre alinhamento e balanceamento.'
      },
      'freios-suspensao': {
        slug: 'freios-suspensao',
        pagePath: 'servicos/freios-suspensao/',
        img: 'assets/photos/services/04-freios-suspensao.jpg',
        webp: 'assets/photos/services/04-freios-suspensao.webp',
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
        waMessage:
          'Olá! Acessei o site da Leo Motors e gostaria de informações sobre freios e suspensão.'
      },
      'ar-condicionado': {
        slug: 'ar-condicionado',
        pagePath: 'servicos/ar-condicionado/',
        img: 'assets/photos/services/05-ar-eletrica-vidros.jpg',
        webp: 'assets/photos/services/05-ar-eletrica-vidros.webp',
        badge: 'A cada 7.000 km',
        title: 'Ar-Condicionado Automotivo',
        desc: 'Climatização limpa, eficiente e saudável para toda a família, com higienização completa e revisão do sistema.',
        bullets: [
          'Troca de filtro de cabine e higienização a cada 7.000 km',
          'Recarga de gás refrigerante e detecção de vazamentos',
          'Manutenção de compressor, condensador e mangueiras',
          'Eliminação de mau odor, fungos e bactérias do sistema'
        ],
        ctaLabel: 'Orçar Ar-Condicionado',
        waMessage:
          'Olá! Acessei o site da Leo Motors e gostaria de informações sobre ar-condicionado automotivo.'
      },
      'funilaria-pintura': {
        slug: 'funilaria-pintura',
        pagePath: 'servicos/funilaria-pintura/',
        img: 'assets/photos/services/06-funilaria-pintura.jpg',
        webp: 'assets/photos/services/06-funilaria-pintura.webp',
        badge: 'Acabamento & Vidros',
        title: 'Funilaria, Pintura & Vidros',
        desc: 'Recuperação de lataria, pintura com acerto de cor, polimento técnico 3M e recuperação de para-brisa sem trocar o vidro.',
        bullets: [
          'Funilaria, lanternagem, para-choques e pintura automotiva',
          'Polimento técnico e revitalização de faróis (linha 3M)',
          'Polimento de para-brisa para melhora visual e economia',
          'Atendimento técnico sem necessidade de remoção do vidro quando aplicável'
        ],
        ctaLabel: 'Orçar Funilaria, Pintura ou Vidros',
        waMessage:
          'Olá! Acessei o site da Leo Motors e gostaria de informações sobre funilaria, pintura e polimento de vidros.'
      },
      'eletrica-baterias': {
        slug: 'eletrica-baterias',
        pagePath: 'servicos/eletrica-baterias/',
        img: 'assets/photos/services/07-eletrica-baterias.jpg',
        webp: 'assets/photos/services/07-eletrica-baterias.webp',
        badge: 'Partida & Carga',
        title: 'Elétrica & Baterias',
        desc: 'Diagnóstico elétrico preciso e baterias das principais marcas para garantir partidas confiáveis todos os dias.',
        bullets: [
          'Baterias Heliar, Bosch, ACDelco e Prestolite',
          'Teste completo de carga, alternador e motor de partida',
          'Reparo de chicotes, fusíveis, vidros elétricos e travas',
          'Revisão de faróis, lanternas e iluminação automotiva'
        ],
        ctaLabel: 'Orçar Elétrica ou Bateria',
        waMessage:
          'Olá! Acessei o site da Leo Motors e gostaria de informações sobre elétrica automotiva e baterias.'
      },
      'injecao-escapamento': {
        slug: 'injecao-escapamentos',
        pagePath: 'servicos/injecao-escapamentos/',
        img: 'assets/photos/services/08-injecao-escapamento.jpg',
        webp: 'assets/photos/services/08-injecao-escapamento.webp',
        badge: 'Desempenho & Consumo',
        title: 'Injeção & Escapamentos',
        desc: 'Motor regulado, econômico e silencioso com peças de primeira linha para veículos nacionais e importados.',
        bullets: [
          'Limpeza de bicos injetores e corpo de borboleta (TBI)',
          'Troca de velas NGK, cabos, bobinas e sensores (sonda lambda)',
          'Escapamento completo Mastra, silencioso e ponteiras',
          'Diagnóstico e substituição de catalisador e coletores'
        ],
        ctaLabel: 'Orçar Injeção ou Escapamento',
        waMessage:
          'Olá! Acessei o site da Leo Motors e gostaria de informações sobre injeção eletrônica e escapamentos.'
      },
      'revisao-preventiva': {
        slug: 'revisao-preventiva',
        pagePath: 'servicos/revisao-preventiva/',
        img: 'assets/photos/services/09-revisao-preventiva.jpg',
        webp: 'assets/photos/services/09-revisao-preventiva.webp',
        badge: 'Segurança & Viagem',
        title: 'Revisão Preventiva',
        desc: 'Check-up completo antes de viajar ou na quilometragem recomendada para evitar imprevistos e gastos maiores.',
        bullets: [
          'Inspeção completa de segurança pré-viagem',
          'Correia dentada Dayco, correia de acessórios e tensores',
          'Sistema de arrefecimento, radiador, aditivo e mangueiras',
          'Filtros Fram, fluidos, iluminação e itens de desgaste'
        ],
        ctaLabel: 'Agendar Revisão Preventiva',
        waMessage:
          'Olá! Acessei o site da Leo Motors e gostaria de informações sobre revisão preventiva.'
      }
    },

    normalizeServiceSlug: function (label) {
      const raw = String(label || '').trim().toLowerCase();
      if (!raw) return 'geral';
      const map = {
        'óleo de motor e câmbio': 'troca-de-oleo',
        'oleo de motor e cambio': 'troca-de-oleo',
        'mecânica geral e scanner': 'mecanica-geral',
        'mecanica geral e scanner': 'mecanica-geral',
        'alinhamento e balanceamento': 'alinhamento-balanceamento',
        'freios e suspensão': 'freios-suspensao',
        'freios e suspensao': 'freios-suspensao',
        'ar-condicionado automotivo': 'ar-condicionado',
        'funilaria, pintura e polimento de vidros': 'funilaria-pintura',
        'elétrica e baterias': 'eletrica-baterias',
        'eletrica e baterias': 'eletrica-baterias',
        'injeção eletrônica e escapamentos': 'injecao-escapamentos',
        'injecao eletronica e escapamentos': 'injecao-escapamentos',
        'revisão preventiva / pré-viagem': 'revisao-preventiva',
        'revisao preventiva / pre-viagem': 'revisao-preventiva',
        'outro serviço': 'outro',
        'outro servico': 'outro'
      };
      if (map[raw]) return map[raw];
      return raw
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '')
        .replace(/[^a-z0-9]+/g, '-')
        .replace(/^-+|-+$/g, '') || 'geral';
    },

    getRootPrefix: function () {
      const root = document.body ? document.body.getAttribute('data-root') : null;
      return root || './';
    },

    buildWhatsAppUrl: function (message, options) {
      const baseText =
        message ||
        'Olá! Acessei o site da Leo Motors e gostaria de solicitar um atendimento para o meu veículo.';
      let finalText = baseText;
      const includeRef = !options || options.includeCampaignRef !== false;

      const consentState =
        global.LeoMotorsConsent && typeof global.LeoMotorsConsent.getState === 'function'
          ? global.LeoMotorsConsent.getState()
          : null;
      const explicitlyRefused = Boolean(
        consentState && consentState.decided && !consentState.analytics && !consentState.marketing
      );

      if (
        includeRef &&
        !explicitlyRefused &&
        global.LeoMotorsUTM &&
        typeof global.LeoMotorsUTM.getCampaignRef === 'function'
      ) {
        const ref = global.LeoMotorsUTM.getCampaignRef();
        if (ref && finalText.indexOf(ref) === -1) {
          finalText = finalText + ' [' + ref + ']';
        }
      }

      return 'https://wa.me/' + config.business.phoneWa + '?text=' + encodeURIComponent(finalText);
    }
  };

  global.LeoMotorsConfig = config;
})(window);
