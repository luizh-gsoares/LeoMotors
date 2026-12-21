# Arquitetura, Configuracao e Guia de Marketing | Leo Motors

Este documento detalha a infraestrutura tecnica, de SEO, rastreamento e LGPD implementada na **Entrega 1** do site da **Leo Motors - Centro Automotivo** (SIA, Brasilia-DF).

---

## 1. Arquitetura Implementada

O projeto foi mantido em **HTML5 + CSS3 + JavaScript modular (Vanilla)**, garantindo carregamento rapido, zero dependencias pesadas e compatibilidade total com GitHub Pages e hospedagens estaticas (incluindo futura migracao para `https://leomotors.com.br`).

### Mapa de arquivos principais

- `src/index.html`: codigo-fonte da pagina inicial institucional.
- `src/css/styles.css`: sistema visual unificado (tema escuro `#0C0D10`, vermelho `#B80E0E`/`#DC2626`, branco `#FFFFFF`, verde WhatsApp `#15803D`, barra fixa mobile e banner/modal LGPD).
- `src/js/config.js`: fonte unica de verdade para dados comerciais confirmados, catalogo de servicos, URLs de WhatsApp e IDs de integracoes (vazios por padrao).
- `src/js/utm.js`: captura e sanitizacao de `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, `utm_term`, `gclid` e `fbclid` com persistencia em `sessionStorage` condicionada ao consentimento LGPD.
- `src/js/consent.js`: gerenciador de consentimento LGPD com **Google Consent Mode v2** (padrao negado para opcionais ate aceite, sem caixas pre-marcadas).
- `src/js/tracking.js`: camada de `dataLayer`, carregamento condicional (e unico) de GTM/GA4/Meta Pixel e disparo automatico de eventos sem vazamento de dados pessoais (PII).
- `src/js/main.js`: interacoes da interface (header, scroll-spy, drawer mobile, modal de servicos, lightbox com navegacao/swipe, carrosseis horizontais e formulario validado via WhatsApp).
- `src/server/.htaccess`: regras Apache/KingHost (HTTPS, canonical host, 404, Gzip, cache e redirecionamentos 301).
- `scripts/build_pages.py`: gerador estatico que compila tudo em `dist/` (HTML, assets, CSS, JS, `.htaccess`, `404.html`, `robots.txt` e `sitemap.xml`), suportando `--base-url`.
- `.github/workflows/deploy-pages.yml`: pipeline de GitHub Actions que gera e publica `dist/` automaticamente no GitHub Pages.
- `docs/`: documentacao tecnica e Manual da Marca (`docs/manual-da-marca.html`), mantidos fora do pacote `dist/`.
- `.env.example`: modelo de variaveis de ambiente sem credenciais reais.

---

## 2. Paginas Criadas

### Institucionais e Conversao
- `/` (`index.html`) - Pagina inicial.
- `/servicos/` - Catalogo geral de servicos.
- `/historia/` - Historia da Leo Motors desde 1998.
- `/estrutura/` - Estrutura fisica da oficina no SIA com galeria real e lightbox.
- `/contato/` - Endereco (estacionamento da Havan), mapa, rotas Google Maps/Waze e formulario via WhatsApp.

### Paginas Individuais de Servicos (SEO Local + Destino de Google Ads / Meta Ads)
- `/servicos/alinhamento-balanceamento/`
- `/servicos/troca-de-oleo/`
- `/servicos/mecanica-geral/`
- `/servicos/freios-suspensao/`
- `/servicos/ar-condicionado/`
- `/servicos/funilaria-pintura/`
- `/servicos/eletrica-baterias/`
- `/servicos/injecao-escapamentos/`
- `/servicos/revisao-preventiva/`

### Landing Pages Focadas para Campanhas
- `/campanhas/alinhamento/`
- `/campanhas/manutencao-preventiva/`

### Privacidade e Sistema
- `/privacidade/` - Politica de Privacidade (LGPD).
- `/cookies/` - Politica de Cookies com botao para alterar preferencias.
- `/404.html` - Pagina de erro personalizada (`noindex`).
- `/manual-da-marca.html` - Documento interno de marca (`noindex, nofollow`, bloqueado no `robots.txt`).

---

## 3. Eventos Disponiveis (`dataLayer`, GA4 e Meta Pixel)

Todos os eventos passam por sanitizacao automatica que bloqueia chaves de dados pessoais (`name`, `nome`, `phone`, `telefone`, `email`, `message`, `mensagem`, `cpf`, `cnpj`, `address`).

| Evento `dataLayer` | Quando dispara | Parametros principais | Mapeamento Meta Pixel (com consentimento `marketing`) |
|---|---|---|---|
| `service_view` | Ao abrir pagina de servico/campanha ou modal de servico na Home | `service_name`, `view_source`, `page_path`, UTMs | `ViewContent` |
| `whatsapp_click` | Clique em qualquer botao/link `wa.me` | `service_name`, `button_location`, `button_type`, `page_path`, UTMs | `Contact` |
| `phone_click` | Clique em qualquer link `tel:` | `service_name`, `button_location`, `button_type`, `page_path`, UTMs | `Contact` |
| `maps_click` | Clique em Google Maps ou Waze | `map_provider`, `button_location`, `page_path`, UTMs | - |
| `form_start` | Primeiro foco/digitacao no formulario (1x por pagina) | `form_id`, `service_name`, `page_path` | - |
| `form_submit` | Submissao valida do formulario para WhatsApp | `form_id`, `service_name`, `has_vehicle_info`, `button_location`, UTMs | - |
| `quote_request` | Solicitacao de orcamento valida encaminhada ao WhatsApp | `form_id`, `service_name`, `has_vehicle_info`, `button_location`, UTMs | `Lead` |
| `faq_interaction` | Abertura de item de Perguntas Frequentes (`<details>`) | `faq_topic`, `service_name`, `page_path` | - |

---

## 4. Como Configurar o Google Tag Manager (GTM)

1. Crie a conta e o conteiner Web no Google Tag Manager para a Leo Motors e copie o ID (`GTM-XXXXXXX`).
2. Abra `js/config.js` e preencha `integrations.gtmId: 'GTM-XXXXXXX'`.
3. Mantenha `integrations.ga4Id: ''` quando usar o GTM para evitar scripts duplicados.
4. No GTM, ative a configuracao **Consent Overview** (Visao Geral de Consentimento) e vincule as tags ao Google Consent Mode v2 (ja enviado por `js/consent.js`).
5. Crie triggers de Evento Personalizado para `whatsapp_click`, `phone_click`, `maps_click`, `service_view`, `form_start`, `form_submit`, `quote_request` e `faq_interaction`.

---

## 5. Como Configurar o Google Analytics 4 (GA4)

- **Via GTM (recomendado):** crie uma tag **Google Tag** no GTM com o ID `G-XXXXXXXXXX` disparando em `All Pages` (condicionada a `analytics_storage`), e tags **GA4 Event** para cada evento personalizado da tabela acima.
- **Standalone (sem GTM):** deixe `gtmId: ''` e preencha `integrations.ga4Id: 'G-XXXXXXXXXX'` em `js/config.js`. O arquivo `js/tracking.js` carregara o `gtag.js` apenas apos consentimento de `analytics`.
- No GA4, cadastre como **Dimensoes Personalizadas** os parametros: `service_name`, `button_location`, `map_provider`, `view_source`, `faq_topic`.

---

## 6. Como Configurar o Meta Pixel (Facebook e Instagram Ads)

1. No Gerenciador de Eventos da Meta, crie o conjunto de dados (Pixel) da conta comercial da Leo Motors e copie o Pixel ID numerico.
2. Em `js/config.js`, preencha `integrations.metaPixelId: 'SEU_PIXEL_ID'`.
3. O script `fbevents.js` so e carregado apos o visitante autorizar a categoria **Publicidade e medicao de campanhas** no banner LGPD.
4. Os eventos `PageView`, `ViewContent`, `Contact` e `Lead` sao disparados automaticamente sem duplicidade.
5. **Nota sobre Conversions API (CAPI):** nao foi implementada nesta etapa pois o site e 100% estatico (sem backend). Devera ser avaliada na Entrega 2 se houver servidor/CRM proprio.

---

## 7. Como Conectar o Google Ads e Acompanhar Conversoes

1. Vincule a propriedade do GA4 a conta do Google Ads (ou configure tags de Conversao do Google Ads dentro do GTM).
2. Diferencie claramente os estagios do funil para nao otimizar campanhas apenas por cliques superficiais:
   - **Micro-conversoes (observacao):** `service_view`, `form_start`, `maps_click`.
   - **Conversoes primarias online:** `quote_request` (formulario encaminhado), `whatsapp_click` (em paginas de servico/campanha), `phone_click`.
   - **Conversoes reais offline (fase seguinte):** atendimento confirmado no WhatsApp, agendamento confirmado e servico efetivamente contratado.
3. **Preparacao para Conversoes Offline:** `js/utm.js` ja captura `gclid` e parametros UTM na sessao consentida, permitindo futuramente integrar o `gclid` a um CRM/planilha comercial para importacao de conversoes offline no Google Ads respeitando a LGPD.

---

## 8. Como Conectar o Google Search Console

1. Acesse `https://search.google.com/search-console` e adicione a propriedade do dominio definitivo (`https://leomotors.com.br` ou o endereco do GitHub Pages).
2. Realize a verificacao via registro DNS TXT (recomendado para dominio proprio) ou meta tag HTML de verificacao.
3. No menu **Sitemaps**, envie `sitemap.xml`.
4. Acompanhe em **Paginas** a indexacao das 18 URLs publicas e verifique se `manual-da-marca.html` e `404.html` permanecem fora do indice.
5. Use **Desempenho** para monitorar consultas locais (ex.: "oficina mecanica SIA", "alinhamento e balanceamento Brasilia", "troca de oleo SIA").

---

## 9. Como Funciona o Consentimento LGPD

- Antes de qualquer decisao do visitante, `js/consent.js` envia `consent: default` com `analytics_storage`, `ad_storage`, `ad_user_data` e `ad_personalization` como `denied`.
- Nenhuma caixa opcional vem pre-marcada.
- O visitante pode **Recusar opcionais**, **Personalizar** ou **Aceitar todos** com o mesmo numero de cliques.
- A escolha fica salva localmente (`leomotors_consent_v1`) e pode ser alterada a qualquer momento pelo link **Preferencias de Cookies** no rodape ou na pagina `/cookies/`.

---

## 10. Como Adicionar Novos Servicos ou Landing Pages

### Novo servico individual
1. Adicione a foto real em `assets/photos/services/` e gere a versao `.webp`.
2. Cadastre o servico em `js/config.js` (`services`) e na lista `SERVICES` em `scripts/build_pages.py`.
3. Execute `python scripts/build_pages.py` para gerar a nova pasta `/servicos/<slug>/index.html` e atualizar o `sitemap.xml` automaticamente.

### Nova landing page de campanha
1. Adicione um novo item na lista `CAMPAIGNS` em `scripts/build_pages.py` (com `slug`, `service_slug`, `title`, `meta_desc`, `symptoms`, `wa_msg` e `faqs`).
2. Execute `python scripts/build_pages.py` para gerar `/campanhas/<slug>/index.html` e atualizar o `sitemap.xml`.

---

## 11. Preparacao para o Dashboard de Marketing (Entrega 2)

A arquitetura ja foi desenhada para alimentar um painel real na Entrega 2 sem retrabalho:
- Todos os eventos seguem nomenclatura estavel (`service_view`, `whatsapp_click`, `phone_click`, `maps_click`, `form_start`, `form_submit`, `quote_request`, `faq_interaction`).
- Parametros padronizados (`service_name`, `button_location`, `page_type`, `utm_source`, `utm_medium`, `utm_campaign`) permitem conectar o GA4 Data API ou exportacao para BigQuery/Looker Studio assim que houver trafego real.
- Nenhum dado ficticio ou metrica simulada foi adicionado ao projeto.

---

## 12. Pendencias que Dependem do Proprietario

Os itens abaixo foram registrados propositalmente sem valores ficticios e aguardam definicao do proprietario da Leo Motors:

1. **IDs de contas de marketing:** `GTM_ID`, `GA4_MEASUREMENT_ID`, `META_PIXEL_ID` e `GOOGLE_ADS_ID`.
2. **Dominio definitivo:** configuracao DNS/HTTPS de `https://leomotors.com.br` apontando para a hospedagem e geracao do build com `python scripts/build_pages.py --base-url https://leomotors.com.br`.
3. **Verificacao do Google Search Console** no dominio definitivo.
4. **Foto historica real de 1998** para substituir a imagem conceitual na secao Nossa Historia.
5. **Fotos reais de clientes e antes/depois autorizados** para substituir os 3 slides ilustrativos de apresentacao no final do carrossel de avaliacoes.
6. **Confirmacao formal de encarregado/canal de privacidade** (se houver e-mail institucional proprio alem do telefone comercial `(61) 98412-2993`).
