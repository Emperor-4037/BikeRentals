# Bike Rental Service - Replit Project

## Project Overview

A Python Flask web application demonstrating a bike rental service with:
- Simple authentication (email/password)
- Graph-based station network using Dijkstra's algorithm for shortest paths
- Dynamic pricing based on bike type, distance, and time-of-day
- **Interactive San Francisco map with real-time bike tracking**
- Clean web interface for renting and returning bikes

## Architecture

### Backend
- **Framework**: Flask 3.0 with Flask-Login for authentication
- **Database**: SQLite with SQLAlchemy ORM
- **Key Modules**:
  - `app.py` - Main application with routes and API endpoints
  - `models.py` - Database models (User, Station, Bike, Rental, Edge)
  - `graph.py` - Dijkstra's shortest path implementation
  - `pricing.py` - Dynamic pricing engine
  - `seed_data.py` - Database initialization script (San Francisco locations)

### Frontend
- Jinja2 templates with embedded CSS/JavaScript
- **Leaflet.js** for interactive map visualization
- Responsive design with clean UI
- Real-time price estimation using fetch API
- Animated bike tracking along routes

### Algorithms
- **Dijkstra's Algorithm**: Finds shortest paths between stations for accurate distance-based pricing
- **Dynamic Pricing**: Factors in bike type, distance, and peak/off-peak hours

## Recent Changes

### 2025-10-26 - Map Visualization Upgrade
- **Upgraded visualization from basic circular demo to real San Francisco map**
- Integrated Leaflet.js for interactive mapping
- Added 12 real bike stations across San Francisco with accurate coordinates
- Implemented color-coded markers (green/orange/red) based on bike availability
- Created animated bike tracking showing bikes moving along paths between stations
- Added interactive station popups with bike counts and direct links
- Fixed race condition bugs with proper guards and error handling
- Increased total bikes to 148 across the network

### 2025-10-25 - Initial Project Setup
- Created complete bike rental service application
- Implemented all database models with SQLAlchemy
- Built Dijkstra's shortest path algorithm for route calculation
- Created dynamic pricing engine with peak hour detection
- Developed Flask application with authentication and API endpoints
- Built responsive frontend with 7 HTML templates
- Created database seeding script
- Added comprehensive README with API documentation

## Project Structure

```
├── app.py              # Flask app with routes and API
├── models.py           # Database models
├── graph.py            # Dijkstra's algorithm
├── pricing.py          # Pricing engine
├── seed_data.py        # Database seeding (SF locations)
├── templates/          # Frontend templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── station.html
│   ├── rentals.html
│   ├── payment.html
│   └── visualization.html  # New: Interactive map with bike tracking
├── requirements.txt
└── README.md
```

## Setup Instructions

1. Database is seeded automatically on first run
2. Demo accounts available:
   - alice@example.com / password123
   - bob@example.com / password123
3. Application runs on port 5000
4. Visit `/visualization` for the interactive San Francisco bike map

## Key Features

- User registration and authentication
- 12 interconnected docking stations across San Francisco
- Normal and electric bikes (148 total bikes)
- Shortest path routing using Dijkstra's algorithm
- Dynamic pricing ($5 base + $2-3.50/km × peak multiplier)
- Rental history tracking
- Price estimation before renting
- **Interactive Leaflet.js map with real-time bike tracking animation**
- Color-coded station markers showing availability
- Clickable station cards that zoom to location

## Map Visualization Features

### Station Locations (San Francisco)
- Ferry Building
- Union Square
- Golden Gate Park East
- Mission District
- Fisherman's Wharf
- Civic Center
- Castro Station
- North Beach
- SOMA Tech Hub
- Presidio
- Embarcadero Center
- Haight-Ashbury

### Interactive Features
- **Color-coded markers**: Green (10+ bikes), Orange (5-9 bikes), Red (0-4 bikes)
- **Bike tracking**: Animated bikes moving along paths between stations
- **Station popups**: Click markers to see detailed bike availability
- **Station cards**: Click cards below map to zoom to specific stations
- **Route visualization**: Dashed lines showing connections with distances

## Educational Focus

This project demonstrates:
- Graph algorithms (Dijkstra's shortest path)
- Dynamic pricing logic
- RESTful API design
- Authentication with Flask-Login
- ORM with SQLAlchemy
- Template-based frontend development
- Interactive map visualization with Leaflet.js
- Real-time animations with JavaScript
- Geospatial data handling
