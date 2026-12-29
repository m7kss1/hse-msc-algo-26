import ast
import sys

ACTIVE, DONE = "в пути", "готова"


def analyze(graph: dict) -> tuple[list | None, list | None]:
    state = {}
    order = []
    for start in graph:
        if start in state:
            continue
        state[start] = ACTIVE
        path = [start]
        stack = [iter(graph[start])]
        while path:
            for v in stack[-1]:
                if v not in state:
                    state[v] = ACTIVE
                    path.append(v)
                    stack.append(iter(graph.get(v, [])))
                    break
                if state[v] == ACTIVE:
                    return path[path.index(v):] + [v], None
            else:
                u = path.pop()
                stack.pop()
                state[u] = DONE
                order.append(u)
    order.reverse()
    return None, order


def join(vertices) -> str:
    return " ".join(map(str, vertices)) or "-"


def show(graph: dict) -> None:
    cycle, order = analyze(graph)
    if cycle is not None:
        print("цикл есть")
        print("  " + " -> ".join(map(str, cycle)))
    else:
        print("цикла нет")
        print(f"  порядок {join(order)}")


def trace(graph: dict) -> None:
    print(f"граф {graph}\n")
    print(f" шаг | {'действие':<26} | {'путь':<10} | готовые")
    state = {}
    order = []
    step = 0

    def log(action: str) -> None:
        nonlocal step
        step += 1
        print(f"{step:>4} | {action:<26} | {join(path):<10} | {join(order)}")

    def finish() -> None:
        print()
        show(graph)

    for start in graph:
        if start in state:
            continue
        state[start] = ACTIVE
        path = [start]
        stack = [iter(graph[start])]
        log(f"стартуем с {start}")
        while path:
            u = path[-1]
            for v in stack[-1]:
                if v not in state:
                    state[v] = ACTIVE
                    path.append(v)
                    stack.append(iter(graph.get(v, [])))
                    log(f"идем {u} -> {v}")
                    break
                if state[v] == ACTIVE:
                    log(f"{u} -> {v} это цикл")
                    return finish()
                log(f"{u} -> {v} уже готова")
            else:
                path.pop()
                stack.pop()
                state[u] = DONE
                order.append(u)
                log(f"закрыли {u}")
    finish()


def parse(text: str) -> dict:
    graph = ast.literal_eval(text.strip())
    if not isinstance(graph, dict):
        raise ValueError("нужен словарь со списками соседей")
    return graph


def main(argv: list[str]) -> None:
    if argv and argv[0] == "--trace":
        default = "{1: [2, 3], 2: [4], 3: [4, 5], 4: [6], 5: [6], 7: [5]}"
        trace(parse(" ".join(argv[1:]) or default))
        return
    show(parse(" ".join(argv) if argv else sys.stdin.read()))


if __name__ == "__main__":
    main(sys.argv[1:])
