# Bike Rental Service

A simple, educational bike rental web application built with Python Flask. This demo showcases:
- Simple email/password authentication
- Graph-based station network with Dijkstra's shortest path algorithm
- Dynamic pricing based on bike type, distance, and time-of-day
- Clean web interface for renting and returning bikes

## Features

- **User Authentication**: Simple email/password registration and login
- **Station Network**: 8 pre-seeded docking stations connected as a graph
- **Smart Routing**: Dijkstra's algorithm calculates shortest paths between stations
- **Dynamic Pricing**: 
  - Base price: $5.00
  - Distance cost: $2.00/km (normal) or $3.50/km (electric)
  - Peak hours (7-10 AM, 5-8 PM): +25% surcharge
- **Bike Types**: Normal and Electric bikes
- **Rental Management**: Rent from one station, return to another
- **Rental History**: Track all your past and active rentals
- **Demo Payment Portal**: Mock payment gateway with success confirmation
- **Network Visualization**: Interactive graph showing bike distribution across all stations

## Tech Stack

- **Backend**: Flask 3.0
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login with password hashing
- **Frontend**: Jinja2 templates with embedded CSS/JavaScript
- **Algorithms**: Dijkstra's shortest path (using Python's heapq)

## Project Structure

```
.
├── app.py              # Main Flask application with routes and API endpoints
├── models.py           # Database models (User, Station, Bike, Rental, Edge)
├── graph.py            # Dijkstra's shortest path algorithm
├── pricing.py          # Dynamic pricing engine
├── seed_data.py        # Database seeding script
├── templates/          # HTML templates
│   ├── base.html       # Base template
│   ├── index.html      # Landing page with station list
│   ├── login.html      # Login form
│   ├── register.html   # Registration form
│   ├── station.html    # Station detail and rent form
│   └── rentals.html    # Rental history
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Quick Start

### 1. Install Dependencies

Dependencies are already installed via `requirements.txt`.

### 2. Seed the Database

Run the seeding script to create sample data:

```bash
python seed_data.py
```

This creates:
- 8 docking stations in a connected graph
- 65+ bikes distributed across stations
- 2 demo user accounts:
  - alice@example.com / password123
  - bob@example.com / password123

### 3. Run the Application

```bash
python app.py
```

The app will be available at `http://localhost:5000`

## API Endpoints

All API endpoints return JSON responses.

### Authentication

**Register a new user:**
```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","email":"john@example.com","password":"mypassword"}'
```

**Login:**
```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","password":"password123"}'
```

### Stations

**List all stations:**
```bash
curl http://localhost:5000/api/stations
```

**Get station details:**
```bash
curl http://localhost:5000/api/stations/1
```

### Pricing & Routing

**Get price estimate:**
```bash
curl "http://localhost:5000/api/price-estimate?start_station_id=1&end_station_id=5&bike_type=electric"
```

Response includes:
- Shortest route (list of station IDs and names)
- Distance in kilometers
- Price breakdown with time-of-day multiplier
- Estimated travel time

### Rentals

**Rent a bike:**
```bash
curl -X POST http://localhost:5000/api/rent \
  -H "Content-Type: application/json" \
  -d '{"start_station_id":1,"end_station_id":5,"bike_type":"normal"}'
```

**Return a bike:**
```bash
curl -X POST http://localhost:5000/api/return \
  -H "Content-Type: application/json" \
  -d '{"rental_id":1}'
```

**Get your rentals:**
```bash
curl http://localhost:5000/api/me/rentals
```

## How It Works

### Dijkstra's Algorithm

The station network is represented as an undirected graph where:
- **Nodes**: Docking stations
- **Edges**: Connections between stations with distance in km

When you request a price estimate or rent a bike, the system:
1. Builds an adjacency list from the database
2. Runs Dijkstra's algorithm to find the shortest path
3. Uses the distance in the pricing calculation

See `graph.py` for the implementation.

### Dynamic Pricing

Pricing formula:
```
final_price = (base_price + distance_cost) × time_multiplier
```

Where:
- `base_price` = $5.00
- `distance_cost` = distance_km × per_km_rate
  - Normal bikes: $2.00/km
  - Electric bikes: $3.50/km
- `time_multiplier` = 1.25 during peak hours, 1.0 otherwise

See `pricing.py` for the implementation.

## Database Models

- **User**: Authentication and profile
- **Station**: Docking station with location and capacity
- **Bike**: Individual bikes with type (normal/electric) and status
- **Rental**: Rental records linking users to bikes and stations
- **Edge**: Graph edges connecting stations with distances

## Testing the Demo

1. Visit the homepage and browse available stations
2. Click "Bike Map" to see the network visualization
3. Login with demo account: `alice@example.com` / `password123`
4. Click on a station to see available bikes
5. Select a bike type and destination
6. View the price estimate (calculated using Dijkstra)
7. Confirm rental - you'll be redirected to the payment portal
8. Click "Pay Now" on the demo payment page
9. Watch the success animation and auto-redirect
10. Go to "My Rentals" to see active rentals with payment status
11. Return the bike to complete the rental

## Educational Notes

This is an **educational demo** designed for learning. It intentionally keeps things simple:

- **Authentication**: Simple password hashing, not production-ready
- **No payment processing**: Prices are calculated but not charged
- **Simple session management**: Uses Flask's built-in sessions
- **SQLite database**: Easy to set up, not recommended for production
- **No HTTPS**: Should use HTTPS in production
- **Minimal error handling**: Production apps need comprehensive error handling

### TODO for Production

If you wanted to make this production-ready, you would need to:
- [ ] Add proper input validation and sanitization
- [ ] Implement rate limiting
- [ ] Use PostgreSQL or another production database
- [ ] Add proper logging and monitoring
- [ ] Implement HTTPS/TLS
- [ ] Add CSRF protection
- [ ] Implement proper session management with secure cookies
- [ ] Add payment gateway integration
- [ ] Implement bike availability locking during rental process
- [ ] Add comprehensive error handling
- [ ] Add unit and integration tests
- [ ] Add bike maintenance tracking
- [ ] Implement real-time bike availability updates

## License

This is an educational project. Feel free to use and modify for learning purposes.
