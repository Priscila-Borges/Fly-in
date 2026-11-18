import heapq
from src.models import MapConfig


class PathFinder:
    """Computes optimal paths across the map graph respecting zone movement costs."""

    def __init__(self, map_config: MapConfig) -> None:
        self.map_config: MapConfig = map_config
        self.graph: dict[str, list[tuple[str, int]]] = self._build_graph()

    def _build_graph(self) -> dict[str, list[tuple[str, int]]]:
        """
        Builds an adjacency list from zones and connections, assigning weights:
        - Normal / Priority / Hubs = 1 turn
        - Restricted = 2 turns
        - Blocked = Excluded entirely
        """
        # zones is a dict: {name: ZoneConfig}
        zone_types = {name: zone.zone_type for name, zone in self.map_config.zones.items()}
        
        # Initialize adjacency list using dictionary keys
        graph: dict[str, list[tuple[str, int]]] = {name: [] for name in self.map_config.zones}

        for conn in self.map_config.connections:
            u, v = conn.zone1, conn.zone2
            
            # Skip if destination zone is blocked
            v_type = zone_types.get(v, "normal")
            if v_type == "blocked":
                continue
            
            # Determine weight based on destination zone type
            weight = 2 if v_type == "restricted" else 1

            # Add bidirectional edges
            if u in graph:
                graph[u].append((v, weight))
            if v in graph:
                graph[v].append((u, weight))

        return graph

    def find_shortest_path(self, start: str, end: str) -> list[str]:
        """
        Dijkstra's algorithm using heapq to find the lowest-cost path.
        Returns a list of zone names representing the path (excluding the start zone).
        """
        pq: list[tuple[int, str, list[str]]] = [(0, start, [])]
        visited: set[str] = set()

        while pq:
            cost, current, path = heapq.heappop(pq)

            if current in visited:
                continue
            visited.add(current)

            if current == end:
                return path

            for neighbor, weight in self.graph.get(current, []):
                if neighbor not in visited:
                    heapq.heappush(pq, (cost + weight, neighbor, path + [neighbor]))

        return []