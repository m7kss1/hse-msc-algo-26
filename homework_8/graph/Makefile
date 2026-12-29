PY ?= python3
ARGS ?=

.PHONY: help run test examples demo clean
.DEFAULT_GOAL := help

help:
	@echo "  make run       найти компоненты своего графа (args/stdin)"
	@echo "  make test      прогнать тесты"
	@echo "  make examples  примеры"
	@echo "  make demo      пошаговая визуализация"
	@echo "  make clean     очистить"

run:
	@$(PY) graph.py $(ARGS)

test:
	@$(PY) -m unittest -v test_graph.py

examples:
	@$(PY) graph.py "{1: [2, 3], 2: [1], 3: [1], 4: [5], 5: [4], 6: []}"
	@$(PY) graph.py "{1: [2], 3: [3]}"
	@$(PY) graph.py "{}"

demo:
	@$(PY) graph.py --trace

clean:
	@$(PY) -c "import shutil; shutil.rmtree('__pycache__', ignore_errors=True)"
