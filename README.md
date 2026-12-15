# ARA 547 — Acessibilidade

![Demonstração do ARA 547: lupa deslizando sobre a página enquanto o contraste do rodapé é corrigido](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo do ARA 547: lupa sobre uma página com amostras de cinza">

**Uma lupa sobre a sua página: contraste WCAG medido, corrigido e auditado — tudo na sua máquina.**

Agente de domínio da família ARA (5xx). Local e privado: só biblioteca
padrão do Python, sem conta, sem nuvem, sem enviar seu HTML para serviço
algum. A interface é um objeto — uma folha sobre a mesa de madeira com uma
lupa que segue o mouse ampliando o trecho sob a lente — e os controles de
contraste mudam as cores da própria página enquanto o medidor responde.

> Bancada de conferência, não certificado: o ARA 547 ajuda a achar
> problemas, mas não garante conformidade legal (LBI, WCAG) nem substitui
> teste com pessoas e leitores de tela reais.

## O que ele faz de verdade

- **Contraste WCAG 2.x**: luminância relativa sRGB e razão
  `(L1 + 0,05) / (L2 + 0,05)`, com vereditos AA/AAA para texto normal e
  grande. Preto sobre branco dá 21.00:1; o cinza clássico `#767676`
  sobre branco dá 4.54:1, mal passando no AA.
- **Correção mínima**: quando um par reprova, ele escurece ou clareia só o
  brilho do texto (mantendo o matiz) até bater a meta. O cinza de rodapé
  `#9aa0a6` (2.64:1) vira `#73777c` (4.51:1).
- **Simulação de daltonismo** (protanopia, deuteranopia, tritanopia e
  acromatopsia) por matrizes de transformação RGB, com a razão de
  contraste recalculada em cada simulação.
- **Auditoria de HTML local** com `html.parser`: `lang`, `<title>`,
  `alt` de imagens, `<label>` de campos, ordem de títulos (h1→h3),
  links vagos ("clique aqui"), botões sem texto, `tabindex` positivo,
  `viewport`, pares `color`/`background` inline com contraste
  insuficiente e índice de legibilidade (Flesch adaptado ao português).

## Demonstração (determinística, offline)

```console
$ ./bin/ara547 demo
ARA 547 — Acessibilidade · demo determinística (offline)
  texto principal              #1a1a1a sobre #ffffff  17.40:1  AAA          ✓ AA
  cinza no limite do AA        #767676 sobre #ffffff  4.54:1  AA           ✓ AA
  cinza claro de rodapé        #9aa0a6 sobre #ffffff  2.64:1  insuficiente ✗ AA
      correção mínima: #73777c (4.51:1, escurecer)
  botão azul                   #ffffff sobre #1d6fb8  5.23:1  AA           ✓ AA
  destaque amarelo no escuro   #f5c518 sobre #1a1a1a  10.68:1  AAA          ✓ AA
  alerta vermelho              #b00020 sobre #fdecea  6.41:1  AA           ✓ AA

Auditoria da página de exemplo: nota 4/100, 7 erros, 3 avisos
  [erro] img-alt: <img src='pao.jpg'> sem atributo alt
  [aviso] link-vago: link 'clique aqui' não diz o destino
  ...
Legibilidade: índice 78.1 (muito fácil), 41 palavras em 3 frases
```

A página-problema da demo é `exemplo/pagina.html` (nota 4/100); a versão
corrigida, `exemplo/pagina-acessivel.html`, tira 100/100 sem nenhum achado.

![Print da interface: folha com lupa e painel de contraste](assets/print.png)

![Gráfico de barras com a razão de contraste dos pares da demo](assets/grafico.svg)

O `grafico.svg` é gerado pelo próprio código (`./bin/ara547 grafico`) e é
determinístico byte a byte — o CI confere com `diff`.

## Como rodar

Requer Python 3.10+. Nada para instalar.

```bash
./bin/ara547 demo                          # demonstração offline
./bin/ara547 contraste '#9aa0a6' '#ffffff' # razão WCAG + correção + simulações (JSON)
./bin/ara547 auditar exemplo/pagina.html   # auditoria de um HTML seu (JSON)
./bin/ara547 grafico                       # regenera assets/grafico.svg
./bin/ara547 serve                         # interface em http://127.0.0.1:5470
make test                                  # suíte de testes
```

## Interface web

`./bin/ara547 serve` sobe **só em `127.0.0.1:5470`**: a folha com a lupa
arrastável, seletores de cor do texto e do fundo, controle deslizante de
brilho, medidor com selos AA/AAA, botão de aplicar a correção mínima,
amostras de daltonismo e a prancheta de auditoria (cole o HTML e receba
nota e achados). Sem CDN e sem fonte externa.

## API JSON local

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara547", ...}` |
| `GET /api/demo` | pares da demo + auditoria + simulações |
| `POST /api/contraste` | `{"frente": "#9aa0a6", "fundo": "#ffffff"}` → razão, vereditos, correção e simulações |
| `POST /api/auditar` | `{"html": "..."}` → nota, achados, resumo e legibilidade |

## Testes

```bash
python3 -m unittest discover -s tests -v
```

Cobrem o núcleo (21:1 do preto/branco, cinza no limite do AA, correção
que atinge a meta nos dois sentidos, simulação), a auditoria (página da
demo acha os 10 problemas; página corrigida tira 100), a CLI, o gráfico
determinístico e o servidor (health, página e os dois POSTs).

## Privacidade

Tudo roda na sua máquina: o HTML auditado nunca sai dela, o servidor escuta
só em `127.0.0.1` e não há telemetria, conta ou dependência externa.

## Licença

MIT — veja [LICENSE](LICENSE). Copyright (c) 2026 allyxzs.
