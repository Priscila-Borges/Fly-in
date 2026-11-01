from parser import MapParser

def main():
    map_file_path = "sample_map.txt"

    print(f"Reading and parsing from: {map_file_path}...\n")

    try:
        parser = MapParser(map_file_path)

        map_config = parser.parse()

        print("Success! Map parsed completely")
        print("-" * 40)
        print(f"• Number of Drones: {map_config.nb_drones}")
        print(f"• Start Hub Name:   {map_config.start_hub_name}")
        print(f"• End Hub Name:     {map_config.end_hub_name}")
        print(f"• Total Zones:      {len(map_config.zones)}")
        print(f"• Total Connections:{len(map_config.connections)}")
        print("-" * 40)

        print("\nZones found in map:")
        for name, zone in map_config.zones.items():
            print(f"  - {name} at ({zone.x}, {zone.y}) [Type: {zone.zone_type}, Color: {zone.color}]")

        print("\nConnections found in map:")
        for conn in map_config.connections:
            print(f"  - {conn.zone1} <---> {conn.zone2} (Capacity: {conn.max_link_capacity})")

    except Exception as e:
        print(f"\nParse Error: {e}")

if __name__ == "__main__":
    main()
