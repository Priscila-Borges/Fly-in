import heapq
from models import MapConfig


class PathFinder:
    """
    Computes optimal paths across the map graph
    respecting zone movement costs.
    """

    def __init__(self, map_config: MapConfig) -> None:
        self.map_config: MapConfig = map_config
        self.graph: dict[str, list[tuple[str, int]]] = self._build_graph()

    def _build_graph(self) -> dict[str, list[tuple[str, int]]]:
        """Builds an adjacency list from zones
        and connections, assigning weights:
        - Normal / Priority / Hubs = 1 turn
        - Restricted = 2 turns
        - Blocked = Excluded entirely
        """
        zone_types: dict[str, str] = {}
        for zone_name, zone_obj in self.map_config.zones.items():
            zone_types[zone_name] = zone_obj.zone_type

        graph: dict[str, list[tuple[str, int]]] = {}
        for zone_name in self.map_config.zones:
            graph[zone_name] = []

        for connection in self.map_config.connections:
            source_zone = connection.zone1
            destination_zone = connection.zone2

            destination_type = zone_types.get(destination_zone, "normal")

            if destination_type == "blocked":
                continue

            if destination_type == "restricted":
                movement_weight = 2
            else:
                movement_weight = 1

            if source_zone in graph:
                graph[source_zone].append((destination_zone, movement_weight))

            if destination_zone in graph:
                graph[destination_zone].append((source_zone, movement_weight))

        return graph

    def find_shortest_path(
        self,
        start_zone_name: str,
        end_zone_name: str,
        temporarily_blocked: set[str] | None = None,
    ) -> list[str]:
        """Dijkstra's algorithm using heapq to find the lowest-cost path.

        Returns a list of zone names representing the path
        (excluding the start zone).
        """
        if temporarily_blocked is None:
            temporarily_blocked = set()

        zone_types = {
            name: obj.zone_type for name, obj in self.map_config.zones.items()
        }
        initial_bias = (
            0 if zone_types.get(start_zone_name, "normal") == "priority" else 1
        )

        # Queue elements:
        # (accumulated_cost, priority_bias, current_zone, path_taken)
        priority_queue: list[tuple[int, int, str, list[str]]] = [
            (0, initial_bias, start_zone_name, [])
        ]

        visited_zones: set[str] = set()

        while priority_queue:
            accumulated_cost, _, current_zone, path_taken = heapq.heappop(
                priority_queue
            )

            if current_zone in visited_zones:
                continue
            visited_zones.add(current_zone)

            if current_zone == end_zone_name:
                return path_taken

            neighbors = self.graph.get(current_zone, [])
            for neighbor_zone, movement_weight in neighbors:
                if neighbor_zone in temporarily_blocked:
                    continue

                if neighbor_zone not in visited_zones:
                    new_total_cost = accumulated_cost + movement_weight
                    new_path = path_taken + [neighbor_zone]
                    neighbor_bias = (
                        0
                        if zone_types.get(neighbor_zone, "normal")
                        == "priority"
                        else 1
                    )

                    heapq.heappush(
                        priority_queue,
                        (
                            new_total_cost,
                            neighbor_bias,
                            neighbor_zone,
                            new_path,
                        ),
                    )

        return []
