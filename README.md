# LEOMOTORS | Site Oficial & Manual da Marca

Site institucional estático da **LEOMOTORS Centro Automotivo (Nacionais e Importados, Brasília-DF, desde 1998)** estruturado na raiz do repositório para publicação direta em produção via **GitHub Pages**.

## Estrutura de Produção

- `index.html`: Página principal (10 serviços com detalhamento técnico, checklist interativo de 17 pontos, galeria da estrutura com lightbox, 24 marcas parceiras, reputação Google 4,7 ★, mapa do SIA e agendamento via WhatsApp).
- `manual-da-marca.html`: Manual da Marca interativo (acessível por URL direta `/manual-da-marca.html` para consulta interna e exportação em PDF).
- `css/styles.css`: Design system e estilos responsivos.
- `js/main.js`: Interações da página.
- `assets/`: Logotipos (`logos/`), fotografias (`photos/`), 24 marcas parceiras (`brands/`).
- `MANUAL_DA_MARCA.md`: Versão Markdown consolidada do Manual da Marca.

## Publicação no GitHub Pages

1. Envie o repositório para o GitHub (branch `main`).
2. Acesse **Settings → Pages**.
3. Em **Build and deployment → Source**, selecione **Deploy from a branch**.
4. Selecione a branch `main` e a pasta **`/ (root)`**, e clique em **Save**.
5. O site será publicado em `https://<seu-usuario>.github.io/<nome-do-repo>/`.
