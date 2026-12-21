# Checklist de Publicacao e Pos-Deploy | Leo Motors

Use esta checklist antes e depois de publicar o site em producao (seja no GitHub Pages ou no dominio definitivo `https://leomotors.com.br`).

---

## 1. Pre-Publicacao (Codigo e Conteudo)

- [ ] Confirmar telefone unico `(61) 98412-2993` em todas as paginas (zero telefones fixos antigos).
- [ ] Confirmar endereco atualizado `SIA Trecho 14, Lote 05 (estacionamento da Havan), Brasilia - DF, CEP 71200-100`.
- [ ] Testar cliques em todos os links de navegacao (Home, `/servicos/`, 9 paginas de servicos, `/historia/`, `/estrutura/`, `/contato/`, `/campanhas/*`, `/privacidade/`, `/cookies/`).
- [ ] Testar botoes de WhatsApp com mensagem contextualizada em desktop e mobile.
- [ ] Testar formulario de pre-agendamento: validacao de campos obrigatorios, abertura do WhatsApp com dados preenchidos e exibicao do aviso de confirmacao.
- [ ] Testar barra fixa de contato no mobile (Ligar + WhatsApp) e confirmar ausencia de sobreposicao no rodape.
- [ ] Testar banner e modal de consentimento LGPD:
  - [ ] Nenhuma caixa opcional marcada por padrao.
  - [ ] Botao "Recusar opcionais" funciona em 1 clique.
  - [ ] Botao "Preferencias de Cookies" no rodape reabre o modal corretamente.

---

## 2. Migracao para Dominio Proprio (`https://leomotors.com.br`)

Quando o proprietario liberar o dominio definitivo:
- [ ] Executar `python scripts/build_pages.py --base-url https://leomotors.com.br` para gerar `dist/` com todos os `canonical`, `og:url`, `og:image`, JSON-LD, `sitemap.xml`, `robots.txt` e `dist/js/config.js` apontando para `https://leomotors.com.br`.
- [ ] Revisar `src/server/.htaccess` (copiado para `dist/.htaccess`) ativando os redirecionamentos 301 das URLs antigas do WordPress.
- [ ] Enviar somente o conteudo interno de `dist/` para a pasta publica (`www/` ou `public_html/`) da hospedagem Apache/KingHost apos backup completo do WordPress anterior.
- [ ] Validar redirecionamento 301 de `http://` para `https://` e de `www.leomotors.com.br` para `leomotors.com.br`.

---

## 3. Analytics, Consentimento e Campanhas

- [ ] Inserir `gtmId` (ou `ga4Id`) e `metaPixelId` reais em `js/config.js` apos criacao das contas.
- [ ] Validar no **GTM Preview / Tag Assistant** que:
  - [ ] Antes do aceite, `consent default` esta `denied` para `analytics_storage` e `ad_storage`.
  - [ ] Nenhum script do Meta Pixel carrega antes do aceite de `marketing`.
  - [ ] Eventos `service_view`, `whatsapp_click`, `phone_click`, `maps_click`, `form_start`, `form_submit`, `quote_request` e `faq_interaction` disparam uma unica vez e sem dados pessoais (PII).
- [ ] Validar captura de UTMs acessando uma URL de teste com `?utm_source=google&utm_medium=cpc&utm_campaign=alinhamento_sia`.
- [ ] Validar no **Meta Pixel Helper** que `PageView`, `ViewContent`, `Contact` e `Lead` nao disparam em duplicidade.

---

## 4. SEO Tecnico e Desempenho

- [ ] Verificar `https://<dominio>/robots.txt` e `https://<dominio>/sitemap.xml` acessiveis com HTTP 200.
- [ ] Testar dados estruturados no **Teste de Pesquisa Aprimorada (Rich Results Test)** do Google.
- [ ] Enviar `sitemap.xml` no Google Search Console.
- [ ] Executar auditoria **Lighthouse** (Mobile e Desktop) nas paginas `/`, `/servicos/alinhamento-balanceamento/` e `/campanhas/alinhamento/` verificando LCP, INP e CLS.
- [ ] Validar compatibilidade visual no Chrome, Firefox, Edge, Safari iOS e Chrome Android.
