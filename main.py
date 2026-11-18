from pathlib import Path
from src.parser import MapParser
from src.pathfinding import PathFinder
from src.simulation import Simulation


def run_single_map(map_path: Path) -> None:
    print("=" * 70)
    print(f"📁 Running Map: {map_path.relative_to(map_path.anchor)}")
    print("=" * 70)

    try:
        # 1. Parse map configuration
        parser = MapParser(str(map_path))
        map_config = parser.parse()

        print(f"✅ Parsed successfully!")
        print(f"   - Drones: {map_config.nb_drones}")
        print(f"   - Start Hub: {map_config.start_hub_name}")
        print(f"   - End Hub: {map_config.end_hub_name}")
        print(f"   - Total Zones: {len(map_config.zones)}")
        print(f"   - Total Connections: {len(map_config.connections)}\n")

        # 2. Compute path using PathFinder
        pathfinder = PathFinder(map_config)
        optimal_path = pathfinder.find_shortest_path(
            map_config.start_hub_name, 
            map_config.end_hub_name
        )

        if not optimal_path:
            print("⚠️  Warning: PathFinder found no valid path for this map layout.")
            return

        print(f"🧭 Optimal Path: {' -> '.join([map_config.start_hub_name] + optimal_path)}")

        # 3. Initialize and run simulation
        sim = Simulation(map_config)
        for drone in sim.drones:
            drone.path = list(optimal_path)

        print("\n🚀 Running Simulation...")
        sim.run()

    except Exception as e:
        print(f"❌ Error while processing {map_path.name}: {e}")
    print("\n" + "=" * 70 + "\n")


def main() -> None:
    maps_root = Path("maps")

    if not maps_root.exists():
        print(f"❌ Error: Maps directory not found at '{maps_root}'.")
        print("Please ensure your map files are placed inside a 'maps/' folder.")
        return

    # Find all map text files recursively (covers easy, hard, challenger subfolders)
    map_files = sorted(list(maps_root.glob("**/*.txt")))

    if not map_files:
        print(f"⚠️  No .txt map files found inside '{maps_root}'.")
        return

    # Interactive Menu Loop
    while True:
        print("\n" + "=" * 50)
        print("🚁 FLY-IN SIMULATION ENGINE - MAP SELECTOR")
        print("=" * 50)
        
        for idx, map_path in enumerate(map_files, start=1):
            rel_path = map_path.relative_to(maps_root)
            print(f"  [{idx:2d}] {rel_path}")
            
        print(f"  [ 0] Exit")
        print("=" * 50)

        choice = input("👉 Choose a map number to run (or 0 to exit): ").strip()

        if choice == "0":
            print("\n👋 Exiting simulation engine. Goodbye!\n")
            break

        if choice.isdigit():
            idx = int(choice)
            if 1 <= idx <= len(map_files):
                chosen_map = map_files[idx - 1]
                print()
                run_single_map(chosen_map)
                input("Press [Enter] to return to the map menu...")
            else:
                print("❌ Invalid selection. Please pick a number from the list.")
        else:
            print("❌ Please enter a valid number.")


if __name__ == "__main__":
    main()