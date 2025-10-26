"""
Graph algorithms for the bike rental service.
Implements Dijkstra's shortest path algorithm to find distances between stations.
"""

import heapq
from models import Station, Edge


def build_graph():
    """
    Build an adjacency list representation of the station graph.
    Returns: dict where keys are station IDs and values are lists of (neighbor_id, distance_km) tuples.
    """
    graph = {}
    
    # Initialize empty adjacency list for each station
    stations = Station.query.all()
    for station in stations:
        graph[station.id] = []
    
    # Add edges (undirected graph, so add both directions)
    edges = Edge.query.all()
    for edge in edges:
        graph[edge.station_a_id].append((edge.station_b_id, edge.distance_km))
        graph[edge.station_b_id].append((edge.station_a_id, edge.distance_km))
    
    return graph


def dijkstra_shortest_path(start_station_id, end_station_id):
    """
    Find the shortest path between two stations using Dijkstra's algorithm.
    
    Args:
        start_station_id: ID of the starting station
        end_station_id: ID of the destination station
    
    Returns:
        tuple: (distance_km, path) where path is a list of station IDs from start to end
        Returns (None, None) if no path exists
    """
    graph = build_graph()
    
    # Priority queue: (distance, current_node, path)
    pq = [(0, start_station_id, [start_station_id])]
    
    # Track visited nodes
    visited = set()
    
    # Distance tracking: station_id -> minimum distance
    distances = {start_station_id: 0}
    
    while pq:
        current_dist, current_node, path = heapq.heappop(pq)
        
        # Skip if already visited
        if current_node in visited:
            continue
        
        # Mark as visited
        visited.add(current_node)
        
        # Found destination
        if current_node == end_station_id:
            return current_dist, path
        
        # Explore neighbors
        if current_node in graph:
            for neighbor, edge_distance in graph[current_node]:
                if neighbor not in visited:
                    new_distance = current_dist + edge_distance
                    
                    # Update if we found a shorter path
                    if neighbor not in distances or new_distance < distances[neighbor]:
                        distances[neighbor] = new_distance
                        heapq.heappush(pq, (new_distance, neighbor, path + [neighbor]))
    
    # No path found
    return None, None


def get_route_info(start_station_id, end_station_id):
    """
    Get detailed route information between two stations.
    
    Args:
        start_station_id: ID of the starting station
        end_station_id: ID of the destination station
    
    Returns:
        dict with distance, path (list of station names), and travel time estimate
        Returns None if no path exists
    """
    distance, path = dijkstra_shortest_path(start_station_id, end_station_id)
    
    if distance is None:
        return None
    
    # Get station names for the path
    station_names = []
    for station_id in path:
        station = Station.query.get(station_id)
        if station:
            station_names.append(station.name)
    
    # Estimate travel time (assuming average speed of 15 km/h for bikes)
    avg_speed_kmh = 15
    travel_time_minutes = int((distance / avg_speed_kmh) * 60)
    
    return {
        'distance_km': round(distance, 2),
        'path': station_names,
        'path_ids': path,
        'travel_time_minutes': travel_time_minutes
    }
