import ast
import heapq
import sys
from itertools import count

INF = float("inf")


def prepare(graph: dict, start) -> dict:
    dist = {}
    for u, edges in graph.items():
        dist[u] = INF
        for v, weight in edges:
            if weight < 0:
                raise ValueError("Дейкстра не работает с отрицательными весами")
            dist.setdefault(v, INF)
    if start not in dist:
        raise ValueError("стартовой вершины нет в графе")
    dist[start] = 0
    return dist


def dijkstra(graph: dict, start) -> tuple[dict, dict]:
    dist = prepare(graph, start)
    parent = {}
    done = set()
    order = count()
    heap = [(0, next(order), start)]
    while heap:
        _, _, u = heapq.heappop(heap)
        if u in done:
            continue
        done.add(u)
        for v, weight in graph.get(u, []):
            candidate = dist[u] + weight
            if candidate < dist[v]:
                dist[v] = candidate
                parent[v] = u
                heapq.heappush(heap, (candidate, next(order), v))
    return dist, parent


def restore_path(parent: dict, start, finish) -> list:
    if finish != start and finish not in parent:
        return []
    path = [finish]
    while path[-1] != start:
        path.append(parent[path[-1]])
    path.reverse()
    return path


def show(graph: dict, start) -> None:
    dist, parent = dijkstra(graph, start)
    print("вершина | расстояние | путь")
    for v, d in dist.items():
        path = " -> ".join(map(str, restore_path(parent, start, v)))
        print(f"{str(v):>7} | {'inf' if d == INF else d:>10} | {path or 'не дойти'}")


def trace(graph: dict, start) -> None:
    dist = prepare(graph, start)
    done = set()
    order = count()
    heap = [(0, next(order), start)]
    print(f"старт {start}\n")
    print(f" шаг | достали | {'что делаем':<26} | {'куча':<16} | " + " ".join(f"{str(v):>3}" for v in dist))
    step = 0
    while heap:
        step += 1
        d, _, u = heapq.heappop(heap)
        changes = []
        if u in done:
            changes.append("старая запись")
        else:
            done.add(u)
            for v, weight in graph.get(u, []):
                candidate = dist[u] + weight
                if candidate < dist[v]:
                    changes.append(f"{v} {dist[v]} -> {candidate}")
                    dist[v] = candidate
                    heapq.heappush(heap, (candidate, next(order), v))
        action = " и ".join(changes) or "ничего не улучшили"
        waiting = " ".join(f"{v}{key}" for key, _, v in sorted(heap)) or "-"
        row = " ".join(f"{value:>3}" for value in dist.values())
        print(f"{step:>4} | {f'{u}{d}':<7} | {action:<26} | {waiting:<16} | {row}")
    print()
    show(graph, start)


def parse(text: str) -> tuple[dict, object]:
    parts = text.rsplit("/", 1)
    if len(parts) != 2:
        raise ValueError("нужны граф и стартовая вершина через /")
    graph, start = (ast.literal_eval(part.strip()) for part in parts)
    if not isinstance(graph, dict):
        raise ValueError("нужен словарь со списками пар из соседа и веса")
    return graph, start


def main(argv: list[str]) -> None:
    if argv and argv[0] == "--trace":
        default = ("{'A': [('B', 4), ('C', 1)], 'B': [('D', 1)], 'C': [('B', 2), ('D', 7)],"
                   " 'D': [('E', 3)], 'E': [], 'F': [('A', 1)]} / 'A'")
        trace(*parse(" ".join(argv[1:]) or default))
        return
    show(*parse(" ".join(argv) if argv else sys.stdin.read()))


if __name__ == "__main__":
    main(sys.argv[1:])
