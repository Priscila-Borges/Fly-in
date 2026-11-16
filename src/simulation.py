from typing import List, Set
from src.models import MapConfig


class Drone:
    """Represents an individual drone navigating through the network."""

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
    """Manages the map configuration, drone fleet, and turn execution."""

    def __init__(self, map_config: MapConfig) -> None:
        self.map_config: MapConfig = map_config
        self.drones: list[Drone] = []
        self._initialize_drones()

    def _initialize_drones(self) -> None:
        """Initializes all drones at the designated start hub."""

        start_zone = self.map_config.start_hub_name
        for i in range(1, self.map_config.nb_drones + 1):
            self.drones.append(Drone(
                drone_id=i,
                current_zone=start_zone,
                path=[]
                ))

    def run(self) -> None:
        """
        Executes the simulation turn-by-turn, printing movements
        in the format D<ID>-<zone>[cite: 13, 15].
        """

        turn = 1
        end_zone = self.map_config.end_hub_name

        while True:
            all_delivered = True
            for drone in self.drones:
                if not drone.is_delivered:
                    all_delivered = False
                    break

            if all_delivered:
                break

            turn_moves: List[str] = []
            claimed_destinations: Set[str] = set()

            for drone in self.drones:
                if drone.is_delivered or drone.path_index >= len(drone.path):
                    continue

                target_zone = drone.path[drone.path_index]

                current_occupied = {
                    d.current_zone
                    for d in self.drones
                    if not d.is_delivered and d.drone_id != drone.drone_id
                }

                is_occupied = (
                    target_zone in current_occupied
                    or target_zone in claimed_destinations
                )

                if is_occupied and target_zone != end_zone:
                    continue

                claimed_destinations.add(target_zone)
                drone.current_zone = target_zone
                drone.path_index += 1

                if target_zone == end_zone:
                    drone.is_delivered = True

                turn_moves.append(f"D{drone.drone_id}-{target_zone}")

            if turn_moves:
                print(f"Turn {turn}: " + " ".join(turn_moves))

            turn += 1

        print("\n All drones delivered!")
