.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara934 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara934 demo

grafico:
	./bin/ara934 grafico assets/grafico.svg

serve:
	./bin/ara934 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara934 grafico /tmp/ara934-grafico-check.svg
	diff assets/grafico.svg /tmp/ara934-grafico-check.svg
	./bin/ara934 demo > /dev/null
	./bin/ara934 leiloar exemplo/leilao.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
