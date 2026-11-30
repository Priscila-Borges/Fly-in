from collections import defaultdict
from src.models import MapConfig
from src.pathfinding import PathFinder

COLOR_MAP = {
    "green": "\033[92m",
    "red": "\033[91m",
    "yellow": "\033[93m",
    "blue": "\033[94m",
    "cyan": "\033[96m",
    "orange": "\033[38;5;208m",
    "purple": "\033[35m",
    "black": "\033[30m",
    "maroon": "\033[31m",
    "gold": "\033[33m",
    "darkred": "\033[31m",
    "violet": "\033[35m",
    "crimson": "\033[31m",
    "magenta": "\033[35m",
    "lime": "\033[92m",
    "rainbow": "\033[95m",
    "none": "\033[0m"
}

class Drone:
    def __init__(
        self,
        drone_id: int,
        current_zone: str,
        path: list[str],
        is_delivered: bool = False,
    ) -> None:
        self.drone_id: int = drone_id
        self.current_zone: str = current_zone
        self.path: list[str] = path
        self.path_index: int = 0
        self.is_delivered: bool = is_delivered


class Simulation:
    def __init__(self, map_config: MapConfig) -> None:
        self.map_config: MapConfig = map_config
        self.drones: list[Drone] = []

        self.zone_capacities: dict[str, int] = {}
        for name, zone in self.map_config.zones.items():
            self.zone_capacities[name] = zone.max_drones

        self._initialize_drones()

    def _initialize_drones(self) -> None:
        start_zone = self.map_config.start_hub_name
        for i in range(1, self.map_config.nb_drones + 1):
            self.drones.append(Drone(
                drone_id=i,
                current_zone=start_zone,
                path=[]
            ))

    def run(self) -> None:
        turn = 1
        end_zone = self.map_config.end_hub_name
        start_zone = self.map_config.start_hub_name
        map_config = self.map_config       

        while True:
            # Check if all drones have finished
            all_delivered = True
            for drone in self.drones:
                if not drone.is_delivered:
                    all_delivered = False
                    break

            if all_delivered:
                break

            turn_moves: list[str] = []

            # Track occupancy before moves
            zone_occupancy_count: dict[str, int] = defaultdict(int)
            for drone in self.drones:
                if not drone.is_delivered:
                    zone_occupancy_count[drone.current_zone] += 1

            claimed_destinations_count: dict[str, int] = defaultdict(int)

            # Evaluate each drone's move for this turn
            for drone in self.drones:
                if drone.is_delivered or drone.path_index >= len(drone.path):
                    continue

                target_zone = drone.path[drone.path_index]
                is_hub = (target_zone == end_zone or target_zone == start_zone)

                # Capacity enforcement & dynamic rerouting loop
                if not is_hub:
                    attempts = 0
                    max_reroute_attempts = 3  # Prevent infinite loops

                    while attempts < max_reroute_attempts:
                        max_allowed = self.zone_capacities.get(target_zone, 1)
                        current_count = (
                            zone_occupancy_count[target_zone] + 
                            claimed_destinations_count[target_zone]
                        )

                        # If the target zone has space, we are good to go!
                        if current_count < max_allowed:
                            break

                        # Otherwise, target is full. Build full zones map based on total demand.
                        full_zones = set()
                        for z_name, cap in self.zone_capacities.items():
                            total_demand = zone_occupancy_count[z_name] + claimed_destinations_count[z_name]
                            if total_demand >= cap:
                                full_zones.add(z_name)

                        # Explicitly ensure the current jammed target is treated as blocked for this calculation
                        full_zones.add(target_zone)

                        # Ask PathFinder for a fresh alternate route avoiding full zones
                        new_path_instance = PathFinder(map_config)
                        new_path = new_path_instance.find_shortest_path(
                            drone.current_zone,
                            end_zone,
                            full_zones
                        )

                        if new_path:
                            drone.path = new_path
                            drone.path_index = 0
                            target_zone = drone.path[drone.path_index]
                            
                            # If the new path's first step is a hub, it's instantly valid
                            if target_zone == end_zone or target_zone == start_zone:
                                break
                            
                            attempts += 1
                        else:
                            # No alternate path found; drone must wait in place this turn
                            target_zone = None
                            break

                # If target_zone is None, the drone couldn't find a path and waits
                if target_zone is None:
                    continue

                claimed_destinations_count[target_zone] += 1
                zone_occupancy_count[drone.current_zone] -= 1
                
                drone.current_zone = target_zone
                drone.path_index += 1

                if target_zone == end_zone:
                    drone.is_delivered = True

                # Get the zone's configured color (defaults to 'none' if missing)
                target_zone_obj = map_config.zones.get(target_zone)
                zone_color_name = target_zone_obj.color if target_zone_obj else "none"
                
                # Retrieve ANSI code, fallback to default blue if unknown
                ansi_color = COLOR_MAP.get(zone_color_name, "\033[94m")

                # Format movement
                drone_tag = f"D{drone.drone_id}"
                zone_tag = f"{ansi_color}{target_zone}\033[0m"
                turn_moves.append(f"{drone_tag}➔{zone_tag}")

            # Visual Terminal Printout
            print(f"\033[1mTurn {turn:2d}\033[0m │ " + " ".join(turn_moves))

            turn += 1

        print(f"\n\033[1;92mAll drones delivered successfully!\033[0m\n")
