# ARA 547 — Acessibilidade
.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara547 demo

grafico:
	./bin/ara547 grafico assets/grafico.svg

serve:
	./bin/ara547 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara547 grafico /tmp/grafico-547.svg
	diff assets/grafico.svg /tmp/grafico-547.svg

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
