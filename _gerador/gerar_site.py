# -*- coding: utf-8 -*-
"""Gera o site estatico do DN Conteudo a partir de dados/materias.json.
Tudo em HTML pronto: nada depende de JavaScript para o conteudo aparecer."""
import json, os, html, sys

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://agenciadn.netlify.app"

EDITORIAS = [
    ("saude", "SAÚDE"), ("educacao", "EDUCAÇÃO"), ("seu-bolso", "SEU BOLSO"),
    ("negocios", "NEGÓCIOS"), ("publicidade-legal", "PUBLICIDADE LEGAL"),
    ("tecnologia", "TECNOLOGIA"), ("esporte", "ESPORTE"), ("meio-ambiente", "MEIO AMBIENTE"),
    ("carros", "CARROS"), ("turismo", "TURISMO"), ("gastronomia", "GASTRONOMIA"),
    ("pets", "PETS"), ("famosos", "FAMOSOS"),
]
MESES = ["janeiro","fevereiro","março","abril","maio","junho","julho",
         "agosto","setembro","outubro","novembro","dezembro"]
e = html.escape

def data_extenso(iso):
    a, m, d = iso.split("-"); return "%d de %s de %s" % (int(d), MESES[int(m)-1], a)
def data_curta(iso):
    a, m, d = iso.split("-"); return "%s/%s/%s" % (d, m, a)
def titulo_bonito(nome):
    return nome[0] + nome[1:].lower()

def cabeca(titulo, descricao, prefixo, canonico, busca=None):
    tag = ('<meta name="claude:search" content="%s">\n' % e(busca)) if busca else ""
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
{tag}<meta name="description" content="{e(descricao)}">
<meta name="author" content="Diário de Notícias">
<link rel="canonical" href="{BASE}{canonico}">
<link rel="stylesheet" href="{prefixo}estilo.css">
</head>
<body class="portal">
"""

def masthead(prefixo, ativa, total, dia):
    abas = ['<a href="%sindex.html"%s>ÚLTIMAS</a>' % (prefixo, ' class="on"' if ativa == "inicio" else "")]
    for chave, nome in EDITORIAS:
        on = ' class="on"' if ativa == chave else ""
        abas.append('<a href="%seditoria/%s.html"%s>%s</a>' % (prefixo, chave, on, e(nome)))
    abas.append('<a href="%sarquivo.html"%s>ARQUIVO</a>' % (prefixo, ' class="on"' if ativa == "arquivo" else ""))
    return f"""<header class="masthead"><div class="env">
  <a class="marca" href="{prefixo}index.html">
    <img class="disco" src="{prefixo}marca/dn.png" alt="Diário de Notícias" width="46" height="46">
    <span><b>Diário de Notícias</b><span class="sub">CONTEÚDO EDITORIAL</span></span>
  </a>
  <div class="hoje"><strong>{e(data_extenso(dia))}</strong><span>{total} matérias no arquivo</span></div>
</div></header>
<nav class="abas"><div class="env">{''.join(abas)}</div></nav>
"""

RODAPE = """<footer class="rodape"><div class="env">
  <strong>Diário de Notícias</strong>
  <span>Conteúdo editorial próprio &middot; São Paulo</span>
  <span class="dir">%s matérias publicadas</span>
</div></footer>
</body>
</html>
"""

def cartao(m, p):
    return (f'<article class="cartao"><span class="selo">{e(m["editoria"])}</span>'
            f'<h3><a href="{p}{m["arquivo"]}">{e(m["titulo"])}</a></h3>'
            f'<p>{e(m["resumo"])}</p><span class="pe">{data_curta(m["data"])}</span></article>')

def linha(m, p):
    return (f'<article><span class="quando">{data_curta(m["data"])}</span><div>'
            f'<h3><a href="{p}{m["arquivo"]}">{e(m["titulo"])}</a></h3>'
            f'<p>{e(m["resumo"])}</p></div></article>')

def gerar(indice):
    total, dia = len(indice), indice[0]["data"]
    os.makedirs(os.path.join(SITE, "editoria"), exist_ok=True)

    # ---------- home ----------
    d, resto = indice[0], indice[1:4]
    busca = ("Portal de conteúdo editorial do jornal Diário de Notícias, com matérias próprias "
             "em 13 editorias: Saúde, Educação, Seu Bolso, Negócios, Publicidade Legal, Tecnologia, "
             "Esporte, Meio Ambiente, Carros, Turismo, Gastronomia, Pets e Famosos. O visitante "
             "navega pelas editorias, lê as matérias assinadas pelo jornal e consulta o arquivo por data.")
    h = [cabeca("Diário de Notícias — Conteúdo",
                "Matérias próprias do Diário de Notícias em 13 editorias, atualizadas todo dia.",
                "", "/", busca),
         masthead("", "inicio", total, dia),
         '<main class="env">',
         f'<section class="capa"><div class="principal"><span class="selo">{e(d["editoria"])}</span>'
         f'<h2><a href="{d["arquivo"]}">{e(d["titulo"])}</a></h2><p>{e(d["resumo"])}</p></div>'
         '<div class="lado">' + "".join(
             f'<article><span class="selo v">{e(m["editoria"])}</span>'
             f'<h3><a href="{m["arquivo"]}">{e(m["titulo"])}</a></h3><p>{e(m["resumo"])}</p></article>'
             for m in resto) + '</div></section>']
    for chave, nome in EDITORIAS:
        itens = [m for m in indice if m["chave"] == chave][:3]
        if not itens: continue
        h.append(f'<section class="bloco"><div class="cab"><span class="selo">{e(nome)}</span>'
                 f'<a href="editoria/{chave}.html">ver tudo &rarr;</a></div>'
                 f'<div class="grade">{"".join(cartao(m, "") for m in itens)}</div></section>')
    h.append("</main>" + RODAPE % total)
    open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write("".join(h))

    # ---------- uma pagina por editoria ----------
    for chave, nome in EDITORIAS:
        itens = [m for m in indice if m["chave"] == chave]
        corpo = "".join(linha(m, "../") for m in itens) or '<p class="carregando">Sem matérias nesta editoria.</p>'
        pag = (cabeca(f"{nome} — Diário de Notícias",
                      f"Matérias de {titulo_bonito(nome)} publicadas pelo Diário de Notícias.",
                      "../", f"/editoria/{chave}.html")
               + masthead("../", chave, total, dia)
               + f'<main class="env"><section class="titulo-secao"><span class="selo">{e(nome)}</span>'
                 f'<h2 style="margin-top:.7rem">{e(titulo_bonito(nome))}</h2>'
                 f'<p>{len(itens)} matéria{"" if len(itens)==1 else "s"} no arquivo</p></section>'
                 f'<section class="bloco lista">{corpo}</section></main>' + RODAPE % total)
        open(os.path.join(SITE, "editoria", chave + ".html"), "w", encoding="utf-8").write(pag)

    # ---------- arquivo ----------
    dias = []
    for m in indice:
        if m["data"] not in dias: dias.append(m["data"])
    blocos = "".join(
        f'<section class="bloco"><div class="cab"><h2>{e(data_extenso(x))}</h2></div><div class="lista">'
        + "".join(linha(m, "") for m in indice if m["data"] == x) + "</div></section>" for x in dias)
    arq = (cabeca("Arquivo — Diário de Notícias",
                  f"Arquivo completo com {total} matérias próprias do Diário de Notícias.",
                  "", "/arquivo.html")
           + masthead("", "arquivo", total, dia)
           + f'<main class="env"><section class="titulo-secao"><span class="selo v">ARQUIVO</span>'
             f'<h2 style="margin-top:.7rem">Arquivo completo</h2>'
             f'<p>{total} matérias publicadas em {len(dias)} dia{"" if len(dias)==1 else "s"}</p>'
             f'</section>{blocos}</main>' + RODAPE % total)
    open(os.path.join(SITE, "arquivo.html"), "w", encoding="utf-8").write(arq)

    # ---------- sitemap ----------
    urls = [(f"{BASE}/", dia), (f"{BASE}/arquivo.html", dia)]
    urls += [(f"{BASE}/editoria/{c}.html", dia) for c, _ in EDITORIAS]
    urls += [(f"{BASE}/{m['arquivo']}", m["data"]) for m in indice]
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls)
          + "</urlset>\n")
    open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8").write(sm)
    open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8").write(
        "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % BASE)

    print("index.html, arquivo.html, %d paginas de editoria, sitemap com %d URLs"
          % (len(EDITORIAS), len(urls)))

if __name__ == "__main__":
    indice = json.load(open(os.path.join(SITE, "dados", "materias.json"), encoding="utf-8"))
    gerar(indice)
