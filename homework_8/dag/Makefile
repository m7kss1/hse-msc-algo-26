PY ?= python3
ARGS ?=

.PHONY: help run test examples demo clean
.DEFAULT_GOAL := help

help:
	@echo "  make run       найти цикл или порядок в своем графе (args/stdin)"
	@echo "  make test      прогнать тесты"
	@echo "  make examples  примеры"
	@echo "  make demo      пошаговая визуализация"
	@echo "  make clean     очистить"

run:
	@$(PY) dag.py $(ARGS)

test:
	@$(PY) -m unittest -v test_dag.py

examples:
	@$(PY) dag.py "{1: [2], 2: [3], 3: [1]}"
	@$(PY) dag.py "{1: [2, 3], 2: [4], 3: [4], 4: []}"
	@$(PY) dag.py "{1: [1]}"
	@$(PY) dag.py "{}"

demo:
	@$(PY) dag.py --trace "{1: [2, 3], 2: [4], 3: [4, 5], 4: [6], 5: [6], 7: [5]}"
	@echo
	@$(PY) dag.py --trace "{1: [2, 3], 2: [3], 3: [4], 4: [5, 2], 5: []}"

clean:
	@$(PY) -c "import shutil; shutil.rmtree('__pycache__', ignore_errors=True)"
