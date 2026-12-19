from collections import defaultdict
from models import MapConfig
from pathfinding import PathFinder

COLOR_MAP = {
    "green": "\033[92m",
    "red": "\033[91m",
    "yellow": "\033[93m",
    "blue": "\033[94m",
    "cyan": "\033[96m",
    "orange": "\033[38;5;208m",
    "purple": "\033[35m",
    "maroon": "\033[31m",
    "gold": "\033[33m",
    "darkred": "\033[31m",
    "violet": "\033[35m",
    "crimson": "\033[31m",
    "magenta": "\033[35m",
    "lime": "\033[92m",
    "rainbow": "\033[95m",
    "none": "\033[0m",
}


class Drone:
    def __init__(
        self,
        drone_id: int,
        current_zone: str,
        path: list[str],
        is_delivered: bool = False,
        in_transit_connection: str | None = None,
        target_zone_after_transit: str | None = None,
    ) -> None:
        self.drone_id: int = drone_id
        self.current_zone: str = current_zone
        self.path: list[str] = path
        self.path_index: int = 0
        self.is_delivered: bool = is_delivered
        self.in_transit_connection: str | None = in_transit_connection
        self.target_zone_after_transit: str | None = target_zone_after_transit


class Simulation:
    def __init__(self, map_config: MapConfig) -> None:
        self.map_config: MapConfig = map_config
        self.capacity_history: list[
            tuple[int, dict[str, int], dict[tuple[str, str], int]]
        ] = []
        self.drones: list[Drone] = []

        # Populate zone capacities (start and end hubs have infinite capacity)
        self.zone_capacities: dict[str, int | float] = {}
        start_hub = self.map_config.start_hub_name
        end_hub = self.map_config.end_hub_name

        for name, zone in self.map_config.zones.items():
            if name in (start_hub, end_hub):
                self.zone_capacities[name] = float("inf")
            else:
                self.zone_capacities[name] = zone.max_drones

        # Populate link capacities
        self.link_capacities: dict[tuple[str, str], int] = {}
        for conn in self.map_config.connections:
            self.link_capacities[(conn.zone1, conn.zone2)] = (
                conn.max_link_capacity
            )
            self.link_capacities[(conn.zone2, conn.zone1)] = (
                conn.max_link_capacity
            )

        self._initialize_drones()

    def _initialize_drones(self) -> None:
        start_zone = self.map_config.start_hub_name
        for i in range(1, self.map_config.nb_drones + 1):
            self.drones.append(
                Drone(drone_id=i, current_zone=start_zone, path=[])
            )

    def _get_colored_tag(self, target_zone: str, text: str) -> str:
        """Retrieves formatted ANSI colored string for terminal logs."""
        zone_obj = self.map_config.zones.get(target_zone)
        color_name = zone_obj.color if zone_obj else "none"
        ansi_color = COLOR_MAP.get(color_name, "\033[94m")
        return f"{ansi_color}{text}\033[0m"

    def _compute_occupancies(
        self,
    ) -> tuple[dict[str, int], dict[tuple[str, str], int]]:
        """Calculates current zone and connection link occupancies."""
        zone_occupancy: defaultdict[str, int] = defaultdict(int)
        link_occupancy: defaultdict[tuple[str, str], int] = defaultdict(int)

        for drone in self.drones:
            if drone.is_delivered:
                continue
            if drone.in_transit_connection:
                parts = drone.in_transit_connection.split("-")
                if len(parts) == 2:
                    link_occupancy[(parts[0], parts[1])] += 1
                    link_occupancy[(parts[1], parts[0])] += 1
            else:
                zone_occupancy[drone.current_zone] += 1

        return zone_occupancy, link_occupancy

    def capacity_report(self) -> str:
        """Returns a formatted turn-by-turn capacity usage report."""
        if not self.capacity_history:
            return ""

        start_hub = self.map_config.start_hub_name
        end_hub = self.map_config.end_hub_name
        lines: list[str] = [
            "=" * 70,
            "TURN-BY-TURN CAPACITY USAGE REPORT",
            "=" * 70,
        ]

        for turn_num, z_occ, l_occ in self.capacity_history:
            lines.append(f"Turn {turn_num:2d}:")
            for zone_name, max_cap in self.zone_capacities.items():
                if zone_name in (start_hub, end_hub):
                    continue
                current_drones = z_occ.get(zone_name, 0)
                max_str = (
                    "∞" if max_cap == float("inf") else str(int(max_cap))
                )
                lines.append(
                    f"  - Zone {zone_name}: {current_drones}/{max_str} drones"
                )

            for (z1, z2), max_cap in self.link_capacities.items():
                if z1 < z2:
                    used_cap = l_occ.get((z1, z2), 0)
                    lines.append(
                        f"  - Connection {z1}-{z2}: {used_cap}/{max_cap} used"
                    )
            lines.append("-" * 50)

        return "\n".join(lines)

    def _handle_transit(self, drone: Drone, turn_moves: list[str]) -> bool:
        """Handles the mandatory second turn of a restricted zone transit."""
        if (
            drone.in_transit_connection is None
            or drone.target_zone_after_transit is None
        ):
            return False

        target_zone: str = drone.target_zone_after_transit
        drone.current_zone = target_zone
        drone.in_transit_connection = None
        drone.target_zone_after_transit = None
        drone.path_index += 1

        if target_zone == self.map_config.end_hub_name:
            drone.is_delivered = True

        colored_zone = self._get_colored_tag(target_zone, target_zone)
        turn_moves.append(f"D{drone.drone_id}➔{colored_zone}")
        return True

    def run(self) -> None:
        turn = 1
        end_zone = self.map_config.end_hub_name
        start_zone = self.map_config.start_hub_name
        map_config = self.map_config

        while not all(drone.is_delivered for drone in self.drones):
            turn_moves: list[str] = []
            zone_occupancy, link_occupancy = self._compute_occupancies()
            claimed_destinations: dict[str, int] = defaultdict(int)

            for drone in self.drones:
                if drone.is_delivered:
                    continue

                # Handle second turn of restricted zone transit
                if self._handle_transit(drone, turn_moves):
                    continue

                if drone.path_index >= len(drone.path):
                    continue

                target_zone = drone.path[drone.path_index]
                target_zone_obj = map_config.zones.get(target_zone)
                is_restricted = (
                    target_zone_obj is not None
                    and target_zone_obj.zone_type == "restricted"
                )

                is_start_or_end = (
                    target_zone == end_zone or target_zone == start_zone
                )

                # Check zone capacity and handle dynamic rerouting
                if not is_start_or_end:
                    max_allowed = self.zone_capacities.get(target_zone, 1)
                    current_count = (
                        zone_occupancy[target_zone]
                        + claimed_destinations[target_zone]
                    )

                    if current_count >= max_allowed:
                        full_zones: set[str] = set()
                        for z_name, cap in self.zone_capacities.items():
                            if z_name == end_zone or z_name == start_zone:
                                continue
                            total_demand = (
                                zone_occupancy[z_name]
                                + claimed_destinations[z_name]
                            )
                            if total_demand >= cap:
                                full_zones.add(z_name)

                        full_zones.add(target_zone)

                        new_path_instance = PathFinder(map_config)
                        new_path = new_path_instance.find_shortest_path(
                            drone.current_zone, end_zone, full_zones
                        )

                        if new_path:
                            drone.path = new_path
                            drone.path_index = 0
                            target_zone = drone.path[drone.path_index]
                            target_zone_obj = map_config.zones.get(target_zone)
                            is_restricted = (
                                target_zone_obj is not None
                                and target_zone_obj.zone_type == "restricted"
                            )
                            is_start_or_end = (
                                target_zone == end_zone or
                                target_zone == start_zone
                            )
                        else:
                            continue

                # Handle restricted zone first turn (connection entry)
                if is_restricted:
                    conn_name = f"{drone.current_zone}-{target_zone}"
                    link_key = (drone.current_zone, target_zone)
                    max_link_cap = self.link_capacities.get(link_key, 1)
                    current_link_count = link_occupancy[link_key]

                    if current_link_count < max_link_cap:
                        drone.in_transit_connection = conn_name
                        drone.target_zone_after_transit = target_zone
                        claimed_destinations[target_zone] += 1
                        link_occupancy[link_key] += 1
                        turn_moves.append(
                            f"D{drone.drone_id}➔\033[33m{conn_name}\033[0m"
                        )
                    continue

                # Handle standard zone movement
                claimed_destinations[target_zone] += 1
                zone_occupancy[drone.current_zone] -= 1

                drone.current_zone = target_zone
                drone.path_index += 1

                if target_zone == end_zone:
                    drone.is_delivered = True

                colored_zone = self._get_colored_tag(target_zone, target_zone)
                turn_moves.append(f"D{drone.drone_id}➔{colored_zone}")

            if turn_moves:
                turn_label = f"\033[1mTurn {turn:2d}\033[0m │"
                moves_str = " ".join(turn_moves)
                print(f"{turn_label} {moves_str}")

            post_zone_occ, post_link_occ = self._compute_occupancies()
            self.capacity_history.append((
                turn,
                dict(post_zone_occ),
                dict(post_link_occ),
            ))

            turn += 1

        print("\n\033[1;92mAll drones delivered successfully!\033[0m\n")
