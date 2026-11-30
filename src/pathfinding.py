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
        zone_types = {}
        for zone_name, zone_obj in self.map_config.zones.items():
            zone_types[zone_name] = zone_obj.zone_type

        graph = {}
        for zone_name in self.map_config.zones:
            graph[zone_name] = []

        for connection in self.map_config.connections:
            source_zone = connection.zone1
            destination_zone = connection.zone2

            destination_type = zone_types.get(destination_zone, "normal")

            if destination_type == "blocked":
                continue

            if destination_type == "priority":
                movement_weight = 1
            elif destination_type == "restricted":
                movement_weight = 4  
            else:
                movement_weight = 2

            if source_zone in graph:
                graph[source_zone].append((destination_zone, movement_weight))

            if destination_zone in graph:
                graph[destination_zone].append((source_zone, movement_weight))     

        return graph

    def find_shortest_path(self, start_zone_name: str, end_zone_name: str, temporarily_blocked: set[str] = None) -> list[str]:
        """
        Dijkstra's algorithm using heapq to find the lowest-cost path.
        Returns a list of zone names representing the path (excluding the start zone).
        """

        if temporarily_blocked is None:
            temporarily_blocked = set()

        # Each item in the queue is a tuple storing: (total_cost, current_zone, path_taken)
        priority_queue = [(0, start_zone_name, [])]

        visited_zones = set()

        while priority_queue:
            accumulated_cost, current_zone, path_taken = heapq.heappop(priority_queue)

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

                    heapq.heappush(priority_queue, (new_total_cost, neighbor_zone, new_path))

        # If the queue empties out and we never hit the end hub, no valid path exists    
        return []
        