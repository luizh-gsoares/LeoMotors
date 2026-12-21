# LEOMOTORS | Centro Automotivo (Nacionais e Importados)

Site institucional e arquitetura de aquisição de clientes da **Leo Motors - Centro Automotivo** (SIA, Brasília-DF, desde 1998), organizado em `src/` (código-fonte) e `dist/` (pacote estático final pronto para publicação em GitHub Pages ou hospedagem Apache/KingHost).

---

## Estrutura de Pastas

```text
LeoMotors/
├── .github/workflows/
│   └── deploy-pages.yml         # Build e deploy automatico de dist/ no GitHub Pages
├── src/                         # Codigo-fonte editavel
│   ├── index.html               # Pagina inicial
│   ├── css/styles.css           # Design system e estilos responsivos
│   ├── js/                      # config.js, utm.js, consent.js, tracking.js, main.js
│   ├── assets/                  # logos/, brands/, photos/ (WebP + JPG fallback)
│   └── server/.htaccess         # Regras Apache/KingHost (HTTPS, 404, Gzip, cache, 301)
├── dist/                        # Build final gerado (ignorado no Git; pronto para upload)
├── scripts/
│   └── build_pages.py           # Gera toda a pasta dist/ (sem dependencias externas)
├── docs/                        # Documentacao tecnica + Manual da Marca (fora de dist/)
│   ├── manual-da-marca.html
│   ├── MANUAL_DA_MARCA.md
│   ├── ARQUITETURA_E_CONFIGURACAO.md
│   ├── CHECKLIST_GOOGLE_BUSINESS_PROFILE.md
│   └── CHECKLIST_PUBLICACAO.md
├── .env.example                 # Modelo de variaveis de integracao (sem credenciais)
└── README.md
```

---

## Desenvolvimento Local

1. Para atualizar `dist/` automaticamente toda vez que você salvar um arquivo em `src/`, rode no terminal:

```bash
python scripts/build_pages.py --watch
```

(Para gerar apenas uma vez sem ficar observando, rode `python scripts/build_pages.py`.)

2. Clique em **Go Live** no VS Code (`.vscode/settings.json` já aponta o Live Server automaticamente para `/dist`, abrindo o site completo em `http://127.0.0.1:5500/`), ou execute:

```bash
python -m http.server 8000 --directory dist
```

Acesse `http://127.0.0.1:8000/`.

---

## Publicação

### 1. Demonstração no GitHub Pages (automática via GitHub Actions)

1. No repositório do GitHub, acesse **Settings -> Pages**.
2. Em **Build and deployment -> Source**, selecione **GitHub Actions**.
3. A cada `push` na branch `main`, o workflow `.github/workflows/deploy-pages.yml` executa `python3 scripts/build_pages.py` e publica automaticamente apenas o conteúdo de `dist/`.

### 2. Produção em Hospedagem Apache / KingHost / cPanel (`https://leomotors.com.br`)

1. Gere o build com o domínio oficial:

```bash
python scripts/build_pages.py --base-url https://leomotors.com.br
```

2. O comando atualiza automaticamente todos os `canonical`, `og:url`, `og:image`, JSON-LD, `sitemap.xml`, `robots.txt` e `dist/js/config.js` para `https://leomotors.com.br`, além de incluir `dist/.htaccess`.
3. Faça backup integral do site anterior antes da troca e envie **somente o conteúdo interno de `dist/`** para a pasta pública (`www/` ou `public_html/`) da hospedagem.
4. Consulte [docs/CHECKLIST_PUBLICACAO.md](docs/CHECKLIST_PUBLICACAO.md) e [docs/ARQUITETURA_E_CONFIGURACAO.md](docs/ARQUITETURA_E_CONFIGURACAO.md) para conectar GTM, GA4, Meta Pixel, Google Ads e Search Console.
