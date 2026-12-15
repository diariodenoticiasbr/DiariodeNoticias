# Diário de Notícias — Conteúdo

Site estático com as matérias próprias do Diário de Notícias, organizadas por editoria.

- `index.html` — portal (abas por editoria, leitura e arquivo)
- `estilo.css` — estilos
- `marca/dn.png` — símbolo do DN
- `materias/*.html` — uma página por matéria (é o arquivo para enviar à Agência Estado)
- `dados/materias.json` — índice de tudo que já foi publicado

A edição diária é gerada automaticamente às 8h e adiciona novos arquivos em `materias/`
e novos registros em `dados/materias.json`. Nada é apagado.

Deploy: site estático, sem build. Publish directory = raiz.
