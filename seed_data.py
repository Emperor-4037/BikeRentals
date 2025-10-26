"""
Database seeding script for the bike rental service.
Creates sample stations, bikes, and edges to demonstrate the system.
Now featuring real San Francisco locations!
"""

from app import app, db
from models import User, Station, Bike, Edge


def seed_database():
    """Seed the database with initial data."""
    
    print("Seeding database...")
    
    # Clear existing data
    db.drop_all()
    db.create_all()
    
    # Create sample users
    user1 = User(name='Alice Johnson', email='alice@example.com')
    user1.set_password('password123')
    
    user2 = User(name='Bob Smith', email='bob@example.com')
    user2.set_password('password123')
    
    db.session.add_all([user1, user2])
    
    # Create stations across San Francisco (real coordinates)
    stations_data = [
        {'name': 'Ferry Building', 'lat': 37.7955, 'lon': -122.3937, 'capacity': 25},
        {'name': 'Union Square', 'lat': 37.7879, 'lon': -122.4075, 'capacity': 30},
        {'name': 'Golden Gate Park East', 'lat': 37.7694, 'lon': -122.4862, 'capacity': 20},
        {'name': 'Mission District', 'lat': 37.7599, 'lon': -122.4148, 'capacity': 22},
        {'name': 'Fisherman\'s Wharf', 'lat': 37.8080, 'lon': -122.4177, 'capacity': 28},
        {'name': 'Civic Center', 'lat': 37.7799, 'lon': -122.4193, 'capacity': 24},
        {'name': 'Castro Station', 'lat': 37.7609, 'lon': -122.4350, 'capacity': 18},
        {'name': 'North Beach', 'lat': 37.8006, 'lon': -122.4106, 'capacity': 20},
        {'name': 'SOMA Tech Hub', 'lat': 37.7749, 'lon': -122.4194, 'capacity': 26},
        {'name': 'Presidio', 'lat': 37.7989, 'lon': -122.4662, 'capacity': 16},
        {'name': 'Embarcadero Center', 'lat': 37.7946, 'lon': -122.3999, 'capacity': 22},
        {'name': 'Haight-Ashbury', 'lat': 37.7692, 'lon': -122.4481, 'capacity': 15},
    ]
    
    stations = []
    for data in stations_data:
        station = Station(
            name=data['name'],
            latitude=data['lat'],
            longitude=data['lon'],
            capacity=data['capacity']
        )
        stations.append(station)
        db.session.add(station)
    
    db.session.commit()
    print(f"Created {len(stations)} stations across San Francisco")
    
    # Create edges (connections between stations with realistic distances in km)
    edges_data = [
        # Downtown / Financial District connections
        (0, 1, 1.2, 6),    # Ferry Building <-> Union Square
        (0, 10, 0.5, 3),   # Ferry Building <-> Embarcadero Center
        (1, 5, 0.8, 4),    # Union Square <-> Civic Center
        (1, 7, 1.5, 7),    # Union Square <-> North Beach
        (10, 7, 1.3, 6),   # Embarcadero <-> North Beach
        
        # North waterfront
        (4, 7, 1.0, 5),    # Fisherman's Wharf <-> North Beach
        (4, 10, 2.5, 12),  # Fisherman's Wharf <-> Embarcadero
        (4, 9, 3.8, 18),   # Fisherman's Wharf <-> Presidio
        
        # Central SF
        (5, 8, 0.6, 3),    # Civic Center <-> SOMA
        (8, 0, 1.5, 7),    # SOMA <-> Ferry Building
        (8, 3, 2.0, 10),   # SOMA <-> Mission
        (5, 3, 1.8, 9),    # Civic Center <-> Mission
        
        # Western SF
        (6, 3, 1.4, 7),    # Castro <-> Mission
        (6, 11, 2.2, 11),  # Castro <-> Haight
        (11, 2, 2.8, 14),  # Haight <-> Golden Gate Park
        (2, 9, 3.5, 17),   # Golden Gate Park <-> Presidio
        
        # Additional connections
        (1, 8, 1.0, 5),    # Union Square <-> SOMA
        (5, 6, 2.5, 12),   # Civic Center <-> Castro
        (7, 9, 3.2, 15),   # North Beach <-> Presidio
        (11, 5, 2.0, 10),  # Haight <-> Civic Center
    ]
    
    for sta_idx, stb_idx, distance, time in edges_data:
        edge = Edge(
            station_a_id=stations[sta_idx].id,
            station_b_id=stations[stb_idx].id,
            distance_km=distance,
            travel_time_minutes=time
        )
        db.session.add(edge)
    
    db.session.commit()
    print(f"Created {len(edges_data)} connections between stations")
    
    # Create bikes distributed across stations
    bike_distributions = [
        (0, 8, 6),    # Ferry Building: 8 normal, 6 electric
        (1, 10, 8),   # Union Square: 10 normal, 8 electric
        (2, 6, 4),    # Golden Gate Park: 6 normal, 4 electric
        (3, 7, 5),    # Mission: 7 normal, 5 electric
        (4, 9, 7),    # Fisherman's Wharf: 9 normal, 7 electric
        (5, 8, 6),    # Civic Center: 8 normal, 6 electric
        (6, 5, 4),    # Castro: 5 normal, 4 electric
        (7, 6, 5),    # North Beach: 6 normal, 5 electric
        (8, 9, 7),    # SOMA: 9 normal, 7 electric
        (9, 5, 3),    # Presidio: 5 normal, 3 electric
        (10, 7, 6),   # Embarcadero: 7 normal, 6 electric
        (11, 4, 3),   # Haight: 4 normal, 3 electric
    ]
    
    total_bikes = 0
    for station_idx, normal_count, electric_count in bike_distributions:
        station_id = stations[station_idx].id
        
        # Create normal bikes
        for _ in range(normal_count):
            bike = Bike(type='normal', status='available', station_id=station_id)
            db.session.add(bike)
            total_bikes += 1
        
        # Create electric bikes
        for _ in range(electric_count):
            bike = Bike(type='electric', status='available', station_id=station_id)
            db.session.add(bike)
            total_bikes += 1
    
    db.session.commit()
    print(f"Created {total_bikes} bikes across all stations")
    
    print("\n=== Database seeded successfully! ===")
    print(f"Location: San Francisco, CA")
    print(f"Stations: {len(stations)}")
    print(f"Connections: {len(edges_data)}")
    print(f"Bikes: {total_bikes}")
    print(f"Users: 2 (alice@example.com / bob@example.com - password: password123)")
    print("\nYou can now start the application!")


if __name__ == '__main__':
    with app.app_context():
        seed_database()
