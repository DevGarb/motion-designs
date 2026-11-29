"""Embute JS e CSS locais dentro de cada HTML do site e apaga os arquivos de texto soltos.

O StatiCrypt só criptografa HTML. Sem este passo, arquivos como dados.js continuariam
públicos mesmo com a página protegida por token.
Uso: python3 embutir_assets.py _site
"""
import re, sys
from pathlib import Path

raiz = Path(sys.argv[1])
SCRIPT = re.compile(r'<script([^>]*?)\ssrc="(?!https?:|//)([^"?#]+)(?:[?#][^"]*)?"([^>]*)>\s*</script>', re.I)
CSS = re.compile(r'<link([^>]*?)rel="stylesheet"([^>]*?)href="(?!https?:|//)([^"?#]+)(?:[?#][^"]*)?"([^>]*)>|<link([^>]*?)href="(?!https?:|//)([^"?#]+\.css)(?:[?#][^"]*)?"([^>]*?)rel="stylesheet"([^>]*)>', re.I)

for html in raiz.rglob("*.html"):
    s = html.read_text(encoding="utf-8")
    def js(m):
        arq = (html.parent / m.group(2)).resolve()
        if not arq.is_file():
            return m.group(0)
        attrs = (m.group(1) + m.group(3)).strip()
        codigo = arq.read_text(encoding="utf-8").replace("</script", "<\\/script")
        return f"<script{(' ' + attrs) if attrs else ''}>\n{codigo}\n</script>"
    def css(m):
        href = m.group(3) or m.group(6)
        arq = (html.parent / href).resolve()
        if not arq.is_file():
            return m.group(0)
        return "<style>\n" + arq.read_text(encoding="utf-8").replace("</style", "<\\/style") + "\n</style>"
    novo = CSS.sub(css, SCRIPT.sub(js, s))
    if novo != s:
        html.write_text(novo, encoding="utf-8")
        print("embutido:", html.relative_to(raiz))

# arquivos de texto que não são páginas: saem do site publicado (continuam na branch)
for ext in ("*.js", "*.mjs", "*.css", "*.json", "*.md", "*.txt", "*.csv"):
    for f in raiz.rglob(ext):
        f.unlink()
        print("removido do site:", f.relative_to(raiz))
