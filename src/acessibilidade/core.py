"""Núcleo do ARA 547 — Acessibilidade (só biblioteca padrão).

O que é real aqui:
- contraste WCAG 2.x: luminância relativa sRGB e razão (L1+0,05)/(L2+0,05);
- vereditos AA/AAA para texto normal e grande;
- correção sugerida: escurece/clareia a cor do texto até atingir a meta;
- simulação de daltonismo por matrizes de transformação RGB (aproximação
  clássica de Brettel/Viénot simplificada — serve para conferir, não é
  diagnóstico);
- auditoria de HTML local (html.parser): lang, título, alt, rótulos,
  ordem de títulos, links vagos, tabindex positivo, viewport e pares
  color/background inline com contraste insuficiente;
- legibilidade aproximada (Flesch adaptado ao português, contagem de
  sílabas por grupos vocálicos).

Nada sai da máquina: nenhum arquivo é enviado a serviço algum e não há
promessa de conformidade legal — é uma bancada de conferência.
"""
from __future__ import annotations

import re
from html.parser import HTMLParser

# ---------------------------------------------------------------- cores

_NOMEADAS = {
    "black": "#000000", "white": "#ffffff", "red": "#ff0000",
    "green": "#008000", "blue": "#0000ff", "gray": "#808080",
    "grey": "#808080", "silver": "#c0c0c0", "maroon": "#800000",
    "navy": "#000080", "teal": "#008080", "orange": "#ffa500",
    "purple": "#800080", "yellow": "#ffff00", "lime": "#00ff00",
}


def parse_cor(valor: str) -> tuple[int, int, int]:
    """Aceita #rgb, #rrggbb, rgb(r,g,b) e nomes CSS comuns."""
    v = valor.strip().lower()
    v = _NOMEADAS.get(v, v)
    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", v)
    if m:
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    m = re.fullmatch(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", v)
    if m:
        rgb = tuple(int(x) for x in m.groups())
        if all(0 <= c <= 255 for c in rgb):
            return rgb  # type: ignore[return-value]
    raise ValueError(f"cor não reconhecida: {valor!r} (use #rrggbb ou rgb(r,g,b))")


def hex_cor(rgb: tuple[int, int, int]) -> str:
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(c))) for c in rgb)


def _linear(canal: int) -> float:
    s = canal / 255.0
    return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4


def luminancia(rgb: tuple[int, int, int]) -> float:
    """Luminância relativa WCAG (0 = preto, 1 = branco)."""
    r, g, b = (_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(frente: str, fundo: str) -> float:
    l1, l2 = luminancia(parse_cor(frente)), luminancia(parse_cor(fundo))
    claro, escuro = max(l1, l2), min(l1, l2)
    return (claro + 0.05) / (escuro + 0.05)


def veredito(razao: float) -> dict:
    return {
        "razao": round(razao, 2),
        "aa_normal": razao >= 4.5,
        "aa_grande": razao >= 3.0,
        "aaa_normal": razao >= 7.0,
        "aaa_grande": razao >= 4.5,
        "nota": ("AAA" if razao >= 7 else "AA" if razao >= 4.5
                 else "AA grande" if razao >= 3 else "insuficiente"),
    }


def analisar_par(frente: str, fundo: str) -> dict:
    f, b = parse_cor(frente), parse_cor(fundo)
    razao = contraste(frente, fundo)
    return {
        "frente": hex_cor(f), "fundo": hex_cor(b),
        "luminancia_frente": round(luminancia(f), 4),
        "luminancia_fundo": round(luminancia(b), 4),
        **veredito(razao),
        "correcao_aa": corrigir(frente, fundo, 4.5),
    }


def corrigir(frente: str, fundo: str, meta: float = 4.5) -> dict:
    """Ajusta só o brilho do texto (mantém o matiz) até bater a meta.

    Busca binária em direção ao preto ou ao branco — o lado que resolve.
    Se já passa, devolve a própria cor.
    """
    f, b = parse_cor(frente), parse_cor(fundo)
    if contraste(frente, fundo) >= meta:
        return {"cor": hex_cor(f), "razao": round(contraste(frente, fundo), 2),
                "ajuste": "nenhum — já passa"}
    for destino, rotulo in (((0, 0, 0), "escurecer"), ((255, 255, 255), "clarear")):
        if contraste(hex_cor(destino), fundo) < meta:
            continue
        lo, hi = 0.0, 1.0
        for _ in range(40):
            meio = (lo + hi) / 2
            cand = tuple(round(f[i] + (destino[i] - f[i]) * meio) for i in range(3))
            if contraste(hex_cor(cand), fundo) >= meta:
                hi = meio
            else:
                lo = meio
        cand = tuple(round(f[i] + (destino[i] - f[i]) * hi) for i in range(3))
        return {"cor": hex_cor(cand),
                "razao": round(contraste(hex_cor(cand), fundo), 2),
                "ajuste": rotulo}
    return {"cor": hex_cor(f), "razao": round(contraste(frente, fundo), 2),
            "ajuste": "impossível só pelo brilho — troque o fundo"}


# Matrizes simplificadas de simulação (RGB linear aproximado em sRGB).
_MATRIZES = {
    "protanopia": ((0.567, 0.433, 0.0), (0.558, 0.442, 0.0), (0.0, 0.242, 0.758)),
    "deuteranopia": ((0.625, 0.375, 0.0), (0.7, 0.3, 0.0), (0.0, 0.3, 0.7)),
    "tritanopia": ((0.95, 0.05, 0.0), (0.0, 0.433, 0.567), (0.0, 0.475, 0.525)),
    "acromatopsia": ((0.299, 0.587, 0.114),) * 3,
}


def simular(cor: str, tipo: str) -> str:
    if tipo not in _MATRIZES:
        raise ValueError(f"tipo desconhecido: {tipo} (use {', '.join(_MATRIZES)})")
    r, g, b = parse_cor(cor)
    m = _MATRIZES[tipo]
    return hex_cor(tuple(round(m[i][0] * r + m[i][1] * g + m[i][2] * b)
                         for i in range(3)))  # type: ignore[arg-type]


def simulacoes(frente: str, fundo: str) -> dict:
    return {tipo: {"frente": simular(frente, tipo), "fundo": simular(fundo, tipo),
                   "razao": round(contraste(simular(frente, tipo),
                                            simular(fundo, tipo)), 2)}
            for tipo in _MATRIZES}


# ------------------------------------------------------------- auditoria

_LINKS_VAGOS = {"clique aqui", "aqui", "saiba mais", "link", "clique", "ver"}


class _Auditor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.achados: list[dict] = []
        self.lang = None
        self.titulo = ""
        self._em_titulo = False
        self.titulos: list[int] = []
        self.imagens = self.imagens_sem_alt = 0
        self.links = 0
        self._link_texto: list[str] | None = None
        self._link_href = ""
        self.campos_sem_rotulo: list[str] = []
        self._rotulos_for: set[str] = set()
        self._campos: list[tuple[str, str]] = []  # (id, tipo)
        self.botoes_sem_texto = 0
        self._botao_texto: list[str] | None = None
        self.tabindex_positivo = 0
        self.viewport = False
        self.pares_inline: list[tuple[str, str]] = []
        self.texto: list[str] = []

    def _erro(self, regra: str, detalhe: str, nivel: str = "erro") -> None:
        self.achados.append({"regra": regra, "nivel": nivel, "detalhe": detalhe})

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self._em_titulo = True
        elif tag == "meta" and a.get("name", "").lower() == "viewport":
            self.viewport = True
        elif re.fullmatch(r"h[1-6]", tag):
            self.titulos.append(int(tag[1]))
        elif tag == "img":
            self.imagens += 1
            if "alt" not in a:
                self.imagens_sem_alt += 1
                self._erro("img-alt", f"<img src={a.get('src', '?')!r}> sem atributo alt")
        elif tag == "a":
            self.links += 1
            self._link_texto, self._link_href = [], a.get("href", "")
        elif tag == "label" and a.get("for"):
            self._rotulos_for.add(a["for"])
        elif tag in ("input", "select", "textarea"):
            tipo = a.get("type", "text").lower()
            if tipo not in ("hidden", "submit", "button", "reset", "image"):
                self._campos.append((a.get("id", ""), tipo))
                if not a.get("aria-label") and not a.get("aria-labelledby"):
                    pass  # conferido no fim, contra os <label for>
                else:
                    self._campos.pop()
        elif tag == "button":
            self._botao_texto = []
        if a.get("tabindex", "").lstrip("-").isdigit() and int(a["tabindex"]) > 0:
            self.tabindex_positivo += 1
            self._erro("tabindex", f"<{tag} tabindex={a['tabindex']}> quebra a ordem natural de foco", "aviso")
        estilo = a.get("style", "")
        cor = re.search(r"(?<![-\w])color\s*:\s*([^;]+)", estilo)
        fundo = re.search(r"background(?:-color)?\s*:\s*([^;]+)", estilo)
        if cor and fundo:
            self.pares_inline.append((cor.group(1).strip(), fundo.group(1).strip()))

    def handle_endtag(self, tag):
        if tag == "title":
            self._em_titulo = False
        elif tag == "a" and self._link_texto is not None:
            texto = " ".join("".join(self._link_texto).split()).lower()
            if not texto:
                self._erro("link-vazio", f"link para {self._link_href!r} sem texto")
            elif texto in _LINKS_VAGOS:
                self._erro("link-vago", f"link {texto!r} não diz o destino", "aviso")
            self._link_texto = None
        elif tag == "button" and self._botao_texto is not None:
            if not "".join(self._botao_texto).strip():
                self.botoes_sem_texto += 1
                self._erro("botao-vazio", "<button> sem texto nem aria-label")
            self._botao_texto = None

    def handle_data(self, data):
        if self._em_titulo:
            self.titulo += data
        if self._link_texto is not None:
            self._link_texto.append(data)
        if self._botao_texto is not None:
            self._botao_texto.append(data)
        if data.strip():
            self.texto.append(data.strip())


def auditar_html(html: str) -> dict:
    p = _Auditor()
    p.feed(html)
    p.close()
    if not p.lang:
        p._erro("html-lang", "<html> sem lang — leitor de tela não sabe o idioma")
    if not p.titulo.strip():
        p._erro("titulo", "página sem <title>")
    if not p.viewport:
        p._erro("viewport", "sem <meta viewport> — zoom e layout móvel sofrem", "aviso")
    h1 = p.titulos.count(1)
    if h1 == 0:
        p._erro("h1", "nenhum <h1> na página")
    elif h1 > 1:
        p._erro("h1", f"{h1} elementos <h1> — o ideal é um só", "aviso")
    for antes, depois in zip(p.titulos, p.titulos[1:]):
        if depois > antes + 1:
            p._erro("ordem-titulos", f"salto de h{antes} para h{depois} pula nível")
    for campo_id, tipo in p._campos:
        if campo_id not in p._rotulos_for:
            p.campos_sem_rotulo.append(campo_id or tipo)
            p._erro("rotulo", f"campo {tipo} (id={campo_id or '—'}) sem <label> associado")
    pares = []
    for frente, fundo in p.pares_inline:
        try:
            analise = analisar_par(frente, fundo)
        except ValueError:
            continue
        pares.append(analise)
        if not analise["aa_normal"]:
            p._erro("contraste-inline",
                    f"texto {analise['frente']} sobre {analise['fundo']}: "
                    f"{analise['razao']:.2f}:1 (AA pede 4.5:1)")
    erros = sum(1 for a in p.achados if a["nivel"] == "erro")
    avisos = len(p.achados) - erros
    nota = max(0, 100 - 12 * erros - 4 * avisos)
    return {
        "nota": nota, "erros": erros, "avisos": avisos,
        "achados": p.achados,
        "resumo": {
            "lang": p.lang, "titulo": p.titulo.strip(),
            "titulos": p.titulos, "imagens": p.imagens,
            "imagens_sem_alt": p.imagens_sem_alt, "links": p.links,
            "campos_sem_rotulo": p.campos_sem_rotulo,
            "botoes_sem_texto": p.botoes_sem_texto,
            "pares_inline": pares,
        },
        "legibilidade": legibilidade(" ".join(p.texto)),
    }


# ----------------------------------------------------------- legibilidade

_VOGAIS = "aeiouáéíóúâêôãõàü"


def _silabas(palavra: str) -> int:
    grupos = re.findall(f"[{_VOGAIS}]+", palavra.lower())
    return max(1, len(grupos))


def legibilidade(texto: str) -> dict:
    palavras = re.findall(r"[A-Za-zÀ-ÿ']+", texto)
    frases = max(1, len(re.findall(r"[.!?…]+", texto)))
    if not palavras:
        return {"palavras": 0, "frases": 0, "indice": None, "faixa": "sem texto"}
    silabas = sum(_silabas(p) for p in palavras)
    # Flesch adaptado ao português (constantes usuais da adaptação).
    indice = 248.835 - 1.015 * (len(palavras) / frases) - 84.6 * (silabas / len(palavras))
    indice = round(max(0.0, min(100.0, indice)), 1)
    faixa = ("muito fácil" if indice >= 75 else "fácil" if indice >= 50
             else "difícil" if indice >= 25 else "muito difícil")
    return {"palavras": len(palavras), "frases": frases, "silabas": silabas,
            "indice": indice, "faixa": faixa}


# ------------------------------------------------------------------ demo

PARES_DEMO = [
    ("#1a1a1a", "#ffffff", "texto principal"),
    ("#767676", "#ffffff", "cinza no limite do AA"),
    ("#9aa0a6", "#ffffff", "cinza claro de rodapé"),
    ("#ffffff", "#1d6fb8", "botão azul"),
    ("#f5c518", "#1a1a1a", "destaque amarelo no escuro"),
    ("#b00020", "#fdecea", "alerta vermelho"),
]

PAGINA_DEMO = """<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title></title></head>
<body>
<h1>Padaria do Bairro</h1>
<h3>Cardápio do dia</h3>
<img src="pao.jpg">
<img src="bolo.jpg" alt="Bolo de fubá fatiado">
<p style="color:#9aa0a6;background:#ffffff">Encomendas pelo telefone da loja.</p>
<a href="/pedidos">clique aqui</a>
<a href="/cardapio">Ver o cardápio completo</a>
<form><input type="email" id="email" placeholder="seu e-mail">
<label for="nome">Nome</label><input type="text" id="nome">
<button></button><button>Enviar pedido</button></form>
<div tabindex="3">atalho</div>
<p>O pão sai do forno às seis da manhã. A fila anda rápido e o café é passado na hora.</p>
</body></html>"""


def demo() -> dict:
    pares = []
    for frente, fundo, rotulo in PARES_DEMO:
        a = analisar_par(frente, fundo)
        a["rotulo"] = rotulo
        pares.append(a)
    auditoria = auditar_html(PAGINA_DEMO)
    return {"pares": pares, "auditoria": auditoria,
            "simulacao_botao": simulacoes("#ffffff", "#1d6fb8")}


def grafico_svg() -> str:
    """Barras das razões de contraste dos pares da demo (determinístico)."""
    pares = demo()["pares"]
    larg, alt, base, topo = 760, 420, 350, 60
    escala = (base - topo) / 22.0
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{larg}" height="{alt}" '
        f'viewBox="0 0 {larg} {alt}" font-family="sans-serif">',
        f'<rect width="{larg}" height="{alt}" fill="#fdfcf8"/>',
        '<text x="30" y="34" font-size="20" font-weight="bold" fill="#1a1a1a">'
        'ARA 547 — razão de contraste WCAG dos pares da demo</text>',
    ]
    for meta, rotulo, cor in ((4.5, "AA texto normal 4.5:1", "#b00020"),
                              (3.0, "AA texto grande 3:1", "#e07b00"),
                              (7.0, "AAA 7:1", "#1d6fb8")):
        y = base - meta * escala
        partes.append(f'<line x1="30" x2="{larg-20}" y1="{y:.1f}" y2="{y:.1f}" '
                      f'stroke="{cor}" stroke-dasharray="6 4"/>')
        partes.append(f'<text x="{larg-24}" y="{y-5:.1f}" font-size="12" '
                      f'text-anchor="end" fill="{cor}">{rotulo}</text>')
    passo = (larg - 70) / len(pares)
    for i, p in enumerate(pares):
        x = 45 + i * passo
        h = p["razao"] * escala
        cor = "#2e7d32" if p["aa_normal"] else "#c62828"
        partes.append(f'<rect x="{x:.0f}" y="{base-h:.1f}" width="{passo-26:.0f}" '
                      f'height="{h:.1f}" fill="{cor}"/>')
        partes.append(f'<rect x="{x:.0f}" y="{base+8}" width="26" height="16" '
                      f'fill="{p["frente"]}" stroke="#999"/>')
        partes.append(f'<rect x="{x+30:.0f}" y="{base+8}" width="26" height="16" '
                      f'fill="{p["fundo"]}" stroke="#999"/>')
        partes.append(f'<text x="{x:.0f}" y="{base-h-8:.1f}" font-size="14" '
                      f'font-weight="bold" fill="#1a1a1a">{p["razao"]:.2f}:1</text>')
        partes.append(f'<text x="{x:.0f}" y="{base+44}" font-size="11" '
                      f'fill="#444">{p["rotulo"][:26]}</text>')
    partes.append(f'<line x1="30" x2="{larg-20}" y1="{base}" y2="{base}" stroke="#333"/>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
