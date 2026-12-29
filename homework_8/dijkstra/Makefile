PY ?= python3
ARGS ?=

.PHONY: help run test examples demo clean
.DEFAULT_GOAL := help

help:
	@echo "  make run       кратчайшие пути в своем графе (args/stdin)"
	@echo "  make test      прогнать тесты"
	@echo "  make examples  примеры"
	@echo "  make demo      пошаговая визуализация"
	@echo "  make clean     очистить"

run:
	@$(PY) dijkstra.py $(ARGS)

test:
	@$(PY) -m unittest -v test_dijkstra.py

examples:
	@$(PY) dijkstra.py "{1: [(2, 7), (3, 2)], 3: [(2, 3)], 4: [(1, 1)]} / 1"
	@$(PY) dijkstra.py "{1: []} / 1"

demo:
	@$(PY) dijkstra.py --trace

clean:
	@$(PY) -c "import shutil; shutil.rmtree('__pycache__', ignore_errors=True)"
