from pydantic import BaseModel, Field, field_validator

class ZoneConfig(BaseModel):
    name: str
    x: int
    y: int
    zone_type: str = "normal"
    color: str = "none"
    max_drones: int = 1
    is_start: bool = False
    is_end: bool = False

    @field_validator("name")
    @classmethod
    def validate_zone_name(cls, z_name: str) -> str:
        if "-" in z_name or " " in z_name:
            raise ValueError(f"Zone name '{z_name}' cannot contain dashes or spaces.")
        return z_name

    @field_validator("zone_type")
    @classmethod
    def validate_zone_type(cls, z_type: str) -> str:
        valid_types = {"normal", "blocked", "restricted", "priority"}
        if z_type not in valid_types:
            raise ValueError(f"Invalid zone type '{z_type}'. Must be one of {valid_types}.")
        return z_type


class ConnectionConfig(BaseModel):
    zone1: str
    zone2: str
    max_link_capacity: int = 1


class MapConfig(BaseModel):
    nb_drones: int
    zones: dict[str, ZoneConfig]
    connections: list[ConnectionConfig]
    start_hub_name: str
    end_hub_name: str


class MapParser:
    def __init__(self, file_path: str):
        self.file_path = file_path

    def parse(self) -> MapConfig:
        nb_drones = None
        zones = {}
        connections = []
        start_hub_name = None
        end_hub_name = None
        
        start_count = 0
        end_count = 0
        seen_connections = set()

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
                    zone_data = self._parse_line_data(line)
                    name = zone_data["name"]

                    if name in zones:
                        raise ValueError(f"Duplicate zone name: {name}")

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
                        max_drones=zone_data["max_drones"]
                    )

                elif line.startswith("connection:"):
                    conn_data = self._parse_line_data(line)
                    z1, z2 = conn_data["zone1"], conn_data["zone2"]

                    conn_key = tuple(sorted([z1, z2]))
                    if conn_key in seen_connections:
                        raise ValueError(f"Duplicate connection between {z1} and {z2}")
                    
                    seen_connections.add(conn_key)

                    new_connection = ConnectionConfig(
                        zone1=conn_data["zone1"],
                        zone2=conn_data["zone2"],
                        max_link_capacity=conn_data["max_link_capacity"]
                    )

                    connections.append(new_connection)
                else:
                    raise ValueError(f"Unknown syntax directive on line {line_num}")

            except Exception as e:
                raise RuntimeError(f"Parse error at line {line_num}: {e}")
                    
        if start_count != 1:
            raise ValueError(f"Map must have exactly 1 start_hub (found {start_count})")
        if end_count != 1:
            raise ValueError(f"Map must have exactly 1 end_hub (found {end_count})")

        for conn in connections:
            if conn.zone1 not in zones or conn.zone2 not in zones:
                raise ValueError(f"Connection links an unknown zone: {conn.zone1} or {conn.zone2}")    
        
        return MapConfig(
            nb_drones=nb_drones,
            zones=zones,
            connections=connections,
            start_hub_name=start_hub_name,
            end_hub_name=end_hub_name
        )

    def _parse_line_data(self, line: str) -> dict:
        parts = line.split(":", 1)
        prefix = parts[0].strip()
        remainder = parts[1].strip()

        metadata = {}       
        if "[" in remainder and "]" in remainder:
            start_index = remainder.find("[")
            end_index = remainder.find("]")

            metadata_string = remainder[start_index + 1 : end_index]
            remainder = remainder[:start_index].strip()
        
            settings = metadata_string.split()
            for setting in settings:
                if "=" in setting:
                    key, value = setting.split('=', 1)
                    metadata[key] = value

        if prefix == "connection":
            z1, z2 = remainder.split("-", 1)
            return {
                "zone1": z1,
                "zone2": z2,
                "max_link_capacity": int(metadata.get("max_link_capacity", 1))
            }
        else:
            tokens = remainder.split()
            return {
                "name": tokens[0],
                "x": int(tokens[1]),
                "y": int(tokens[2]),
                "zone_type": metadata.get("zone", "normal"),
                "color": metadata.get("color", "none"),
                "max_drones": int(metadata.get("max_drones", 1)),
            }
