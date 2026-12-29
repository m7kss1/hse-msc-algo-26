import ast
import sys


def normalize(graph: dict) -> dict:
    links = {}
    for u, neighbors in graph.items():
        links.setdefault(u, {})
        for v in neighbors:
            links.setdefault(v, {})
            links[u][v] = True
            links[v][u] = True
    return links


def components(graph: dict) -> list[list]:
    links = normalize(graph)
    seen = set()
    result = []
    for start in links:
        if start in seen:
            continue
        seen.add(start)
        component = [start]
        for u in component:
            for v in links[u]:
                if v not in seen:
                    seen.add(v)
                    component.append(v)
        result.append(component)
    return result


def join(vertices) -> str:
    return " ".join(map(str, vertices)) or "-"


def trace(graph: dict) -> None:
    links = normalize(graph)
    print("граф после normalize")
    for u, neighbors in links.items():
        print(f"  {u} | {join(neighbors)}")

    print(f"\n шаг | {'старт':<5} | вершина | {'новые соседи':<12} | {'очередь':<10} | компонента")
    seen = set()
    step = 0
    for start in links:
        if start in seen:
            continue
        seen.add(start)
        component = [start]
        for i, u in enumerate(component):
            step += 1
            fresh = [v for v in links[u] if v not in seen]
            seen.update(fresh)
            component += fresh
            mark = str(start) if i == 0 else ""
            print(f"{step:>4} | {mark:<5} | {str(u):<7} | {join(fresh):<12}"
                  f" | {join(component[i + 1:]):<10} | {join(component)}")
    print()
    show(components(graph))


def show(result: list[list]) -> None:
    print(f"компонент {len(result)}")
    for component in result:
        print(f"  {join(component)}")


def parse(text: str) -> dict:
    graph = ast.literal_eval(text.strip())
    if not isinstance(graph, dict):
        raise ValueError("нужен словарь со списками соседей")
    return graph


def main(argv: list[str]) -> None:
    if argv and argv[0] == "--trace":
        default = "{1: [2, 3], 2: [4], 3: [4], 4: [], 5: [6], 6: [5], 7: [7], 8: []}"
        trace(parse(" ".join(argv[1:]) or default))
        return
    show(components(parse(" ".join(argv) if argv else sys.stdin.read())))


if __name__ == "__main__":
    main(sys.argv[1:])
