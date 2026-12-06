from pathlib import Path
from typing import Any
from models import ZoneConfig, ConnectionConfig, MapConfig


class MapParser:
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)

    def parse(self) -> MapConfig:
        nb_drones: int | None = None
        zones: dict[str, ZoneConfig] = {}
        connections: list[ConnectionConfig] = []
        start_hub_name: str | None = None
        end_hub_name: str | None = None

        start_count = 0
        end_count = 0
        seen_connections = set()
        seen_coordinates = set()

        if not self.file_path.exists() or self.file_path.stat().st_size == 0:
            raise ValueError(f"Map file '{self.file_path.name}' is empty.")

        with open(self.file_path, "r") as f:
            lines = f.readlines()

        for line_num, raw_line in enumerate(lines, start=1):
            line = raw_line.strip()

            if not line or line.startswith("#"):
                continue

            try:
                if line.startswith("nb_drones:"):
                    nb_drones = int(line.split(":")[1].strip())

                    if nb_drones <= 0:
                        raise ValueError("Number of drones must be positive.")

                elif line.startswith(("start_hub:", "end_hub:", "hub:")):
                    zone_data = self._parse_line_data(
                        line, line.split(":", 1)[0].strip()
                    )
                    name = zone_data["name"]
                    coord_key = (zone_data["x"], zone_data["y"])

                    if name in zones:
                        raise ValueError(f"Duplicate zone name: {name}")

                    if coord_key in seen_coordinates:
                        raise ValueError(
                            f"Duplicate coordinates ({zone_data['x']}, "
                            f"{zone_data['y']}) shared by zone '{name}'."
                        )

                    seen_coordinates.add(coord_key)

                    if line.startswith("start_hub:"):
                        zone_data["is_start"] = True
                        start_count += 1
                        start_hub_name = name
                    elif line.startswith("end_hub:"):
                        zone_data["is_end"] = True
                        end_count += 1
                        end_hub_name = name

                    zones[name] = ZoneConfig(
                        name=zone_data["name"],
                        x=zone_data["x"],
                        y=zone_data["y"],
                        zone_type=zone_data["zone_type"],
                        color=zone_data["color"],
                        max_drones=zone_data["max_drones"],
                    )

                elif line.startswith("connection:"):
                    conn_data = self._parse_line_data(line, "connection")
                    z1, z2 = conn_data["zone1"], conn_data["zone2"]

                    conn_key = tuple(sorted([z1, z2]))
                    if conn_key in seen_connections:
                        raise ValueError(
                            f"Duplicate connection between {z1} and {z2}"
                        )

                    seen_connections.add(conn_key)

                    new_connection = ConnectionConfig(
                        zone1=conn_data["zone1"],
                        zone2=conn_data["zone2"],
                        max_link_capacity=conn_data["max_link_capacity"],
                    )

                    connections.append(new_connection)
                else:
                    raise ValueError(
                        f"Unknown syntax directive on line {line_num}"
                    )

            except Exception as e:
                raise RuntimeError(f"Parse error at line {line_num}: {e}")

        if start_count != 1:
            raise ValueError(
                f"Map must have exactly 1 start_hub (found {start_count})"
            )
        if end_count != 1:
            raise ValueError(
                f"Map must have exactly 1 end_hub (found {end_count})"
            )

        if (
            start_hub_name in zones
            and zones[start_hub_name].zone_type == "blocked"
        ):
            raise ValueError("Start hub cannot be a blocked zone.")
        if (
            end_hub_name in zones
            and zones[end_hub_name].zone_type == "blocked"
        ):
            raise ValueError("End hub cannot be a blocked zone.")

        for conn in connections:
            if conn.zone1 not in zones or conn.zone2 not in zones:
                raise ValueError(
                    f"Connection links an unknown zone: "
                    f"{conn.zone1} or {conn.zone2}"
                )

        if nb_drones is None or start_hub_name is None or end_hub_name is None:
            raise ValueError("Missing required configuration "
                             "parameters (nb_drones, start_hub, or end_hub).")

        return MapConfig(
            nb_drones=nb_drones,
            zones=zones,
            connections=connections,
            start_hub_name=start_hub_name,
            end_hub_name=end_hub_name,
        )

    def _parse_line_data(self, line: str, prefix: str) -> dict[str, Any]:
        parts = line.split(":", 1)
        remainder = parts[1].strip()

        metadata: dict[str, str] = {}
        if "[" in remainder and "]" in remainder:
            start_index = remainder.find("[")
            end_index = remainder.find("]")

            metadata_string = remainder[start_index + 1:end_index]
            remainder = remainder[:start_index].strip()

            settings = metadata_string.split()

            if prefix == "connection":
                valid_meta_keys = {"max_link_capacity"}
            else:
                valid_meta_keys = {"zone", "color", "max_drones"}

            for setting in settings:
                if "=" in setting:
                    key, value = setting.split("=", 1)
                    if key in valid_meta_keys:
                        if key == "color" and value.isdigit():
                            raise ValueError(f"Invalid color value '{value}'")
                        metadata[key] = value
                    else:
                        raise ValueError(f"unknown value {key}")

        if prefix == "connection":
            z1, z2 = remainder.split("-", 1)
            return {
                "zone1": z1,
                "zone2": z2,
                "max_link_capacity": int(
                    metadata.get("max_link_capacity", "1")
                ),
            }
        else:
            tokens = remainder.split()
            return {
                "name": tokens[0],
                "x": int(tokens[1]),
                "y": int(tokens[2]),
                "zone_type": metadata.get("zone", "normal"),
                "color": metadata.get("color", "none"),
                "max_drones": int(metadata.get("max_drones", "1")),
            }
