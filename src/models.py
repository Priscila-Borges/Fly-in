from pydantic import BaseModel, field_validator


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
            raise ValueError(f"Zone name '{z_name}' "
                             f"cannot contain dashes or spaces.")
        return z_name

    @field_validator("zone_type")
    @classmethod
    def validate_zone_type(cls, z_type: str) -> str:
        valid_types = {"normal", "blocked", "restricted", "priority"}
        if z_type not in valid_types:
            raise ValueError(f"Invalid zone type '{z_type}'. "
                             f"Must be one of {valid_types}.")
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
