from collections import defaultdict
from src.models import MapConfig

# --- ANSI Color Map for Map Config Colors ---
COLOR_MAP = {
    "green": "\033[92m",
    "red": "\033[91m",
    "yellow": "\033[93m",
    "blue": "\033[94m",
    "cyan": "\033[96m",
    "orange": "\033[38;5,208m" if False else "\033[33m", # Fallback to yellow/orange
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

RESET = "\033[0m"
BOLD = "\033[1m"
GREEN = "\033[92m" # For start/success
YELLOW = "\033[93m" # For junctions/waiting
BLUE = "\033[94m" # For standard paths
CYAN = "\033[96m" # For drone IDs
RED = "\033[91m" # For goal/end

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

        print(f"\n{BOLD}{CYAN}🚀 Starting Simulation Fleet ({self.map_config.nb_drones} Drones){RESET}\n")

        while True:
            all_delivered = True
            for drone in self.drones:
                if not drone.is_delivered:
                    all_delivered = False
                    break

            if all_delivered:
                break

            turn_moves: list[str] = []

            # Track occupancy before moves
            zone_occupancy: dict[str, list[int]] = defaultdict(list)
            for drone in self.drones:
                if not drone.is_delivered:
                    zone_occupancy[drone.current_zone].append(drone.drone_id)

            zone_occupancy_count: dict[str, int] = defaultdict(int)
            for drone in self.drones:
                if not drone.is_delivered:
                    zone_occupancy_count[drone.current_zone] += 1

            claimed_destinations_count: dict[str, int] = defaultdict(int)

            for drone in self.drones:
                if drone.is_delivered or drone.path_index >= len(drone.path):
                    continue

                target_zone = drone.path[drone.path_index]
                is_hub = (target_zone == end_zone or target_zone == start_zone)

                current_count = 0
                max_allowed = 1

                if not is_hub:
                    max_allowed = self.zone_capacities.get(target_zone, 1)
                    current_count = (
                        zone_occupancy_count[target_zone] + 
                        claimed_destinations_count[target_zone]
                    )

                    if current_count >= max_allowed:
                        continue  # Drone waits in place              

                claimed_destinations_count[target_zone] += 1
                zone_occupancy_count[drone.current_zone] -= 1
                
                drone.current_zone = target_zone
                drone.path_index += 1

                if target_zone == end_zone:
                    drone.is_delivered = True

               # Get the zone's configured color (defaults to 'none' if missing)
                target_zone_obj = self.map_config.zones.get(target_zone)
                zone_color_name = target_zone_obj.color if target_zone_obj else "none"
                
                # Retrieve ANSI code, fallback to default blue/green if unknown
                ansi_color = COLOR_MAP.get(zone_color_name, "\033[94m")

                # Format movement with colors
                drone_tag = f"\033[96mD{drone.drone_id}\033[0m"
                zone_tag = f"{ansi_color}{target_zone}{RESET}"
                turn_moves.append(f"{drone_tag}➔{zone_tag}")

            # --- Visual Terminal Printout ---
            print(f"{BOLD}Turn {turn:2d}{RESET} │ " + " ".join(turn_moves))
            
            # Optional: Show zone states
            # active_zones = {z: ds for z, ds in zone_occupancy.items() if ds}
            # print(f"       States: {active_zones}")

            turn += 1

        print(f"\n{BOLD}{GREEN}🎉 All drones delivered successfully!{RESET}\n")