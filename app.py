"""
Main Flask application for the bike rental service.
Handles routing, API endpoints, and frontend rendering.
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Station, Bike, Rental
from graph import get_route_info
from pricing import calculate_price, get_price_breakdown
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bike_rental.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Setup Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login."""
    return User.query.get(int(user_id))


# ===== WEB ROUTES (Frontend) =====

@app.route('/')
def index():
    """Landing page showing all stations."""
    stations = Station.query.all()
    return render_template('index.html', stations=stations)


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page."""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Validate input
        if not all([name, email, password]):
            flash('All fields are required', 'error')
            return render_template('register.html')
        
        # Check if user exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return render_template('register.html')
        
        # Create new user
        user = User(name=name, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page."""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    """User logout."""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))


@app.route('/station/<int:station_id>')
def station_detail(station_id):
    """Station detail page showing available bikes."""
    station = Station.query.get_or_404(station_id)
    available_bikes = Bike.query.filter_by(station_id=station_id, status='available').all()
    all_stations = Station.query.all()
    return render_template('station.html', station=station, bikes=available_bikes, all_stations=all_stations)


@app.route('/rentals')
@login_required
def my_rentals():
    """User's rental history page."""
    rentals = Rental.query.filter_by(user_id=current_user.id).order_by(Rental.start_time.desc()).all()
    active_rentals = [r for r in rentals if r.end_time is None]
    completed_rentals = [r for r in rentals if r.end_time is not None]
    return render_template('rentals.html', active_rentals=active_rentals, completed_rentals=completed_rentals)


@app.route('/payment/<int:rental_id>')
@login_required
def payment(rental_id):
    """Payment page for a rental."""
    rental = Rental.query.get_or_404(rental_id)
    
    if rental.user_id != current_user.id:
        flash('Unauthorized access', 'error')
        return redirect(url_for('index'))
    
    return render_template('payment.html', rental=rental)


@app.route('/payment/complete/<int:rental_id>', methods=['POST'])
@login_required
def payment_complete(rental_id):
    """Complete demo payment."""
    rental = Rental.query.get_or_404(rental_id)
    
    if rental.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Mark payment as completed
    rental.payment_status = 'completed'
    db.session.commit()
    
    flash(f'Payment of ${rental.price:.2f} completed successfully!', 'success')
    return jsonify({'success': True, 'message': 'Payment completed'}), 200


@app.route('/visualization')
def visualization():
    """Visualization page showing bike distribution across stations."""
    stations = Station.query.all()
    from models import Edge as EdgeModel
    edges = EdgeModel.query.all()
    
    # Prepare data for visualization
    station_data = []
    for station in stations:
        station_data.append({
            'id': station.id,
            'name': station.name,
            'normal_count': station.available_bikes_count('normal'),
            'electric_count': station.available_bikes_count('electric'),
            'total_bikes': Bike.query.filter_by(station_id=station.id).count()
        })
    
    edge_data = []
    for edge in edges:
        edge_data.append({
            'from': edge.station_a_id,
            'to': edge.station_b_id,
            'distance': edge.distance_km
        })
    
    return render_template('visualization.html', stations=station_data, edges=edge_data)


# ===== API ENDPOINTS =====

@app.route('/api/register', methods=['POST'])
def api_register():
    """API: Register a new user."""
    data = request.get_json()
    
    if not all(k in data for k in ['name', 'email', 'password']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 400
    
    user = User(name=data['name'], email=data['email'])
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'message': 'User registered successfully',
        'user_id': user.id
    }), 201


@app.route('/api/login', methods=['POST'])
def api_login():
    """API: User login."""
    data = request.get_json()
    
    if not all(k in data for k in ['email', 'password']):
        return jsonify({'error': 'Missing email or password'}), 400
    
    user = User.query.filter_by(email=data['email']).first()
    
    if user and user.check_password(data['password']):
        login_user(user)
        return jsonify({
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email
            }
        }), 200
    
    return jsonify({'error': 'Invalid credentials'}), 401


@app.route('/api/stations', methods=['GET'])
def api_stations():
    """API: List all stations with available bike counts."""
    stations = Station.query.all()
    return jsonify({
        'stations': [s.to_dict() for s in stations]
    }), 200


@app.route('/api/stations/<int:station_id>', methods=['GET'])
def api_station_detail(station_id):
    """API: Get station details and available bikes."""
    station = Station.query.get_or_404(station_id)
    bikes = Bike.query.filter_by(station_id=station_id, status='available').all()
    
    return jsonify({
        'station': station.to_dict(),
        'bikes': [b.to_dict() for b in bikes]
    }), 200


@app.route('/api/price-estimate', methods=['GET'])
def api_price_estimate():
    """API: Get price estimate for a potential rental."""
    start_id = request.args.get('start_station_id', type=int)
    end_id = request.args.get('end_station_id', type=int)
    bike_type = request.args.get('bike_type', 'normal')
    
    if not all([start_id, end_id]):
        return jsonify({'error': 'Missing station IDs'}), 400
    
    if bike_type not in ['normal', 'electric']:
        return jsonify({'error': 'Invalid bike type'}), 400
    
    # Get route info using Dijkstra
    route_info = get_route_info(start_id, end_id)
    
    if not route_info:
        return jsonify({'error': 'No route found between stations'}), 404
    
    # Calculate price
    price_breakdown = get_price_breakdown(bike_type, route_info['distance_km'])
    
    return jsonify({
        'route': route_info,
        'pricing': price_breakdown
    }), 200


@app.route('/api/rent', methods=['POST'])
def api_rent():
    """API: Rent a bike."""
    data = request.get_json()
    
    if not all(k in data for k in ['start_station_id', 'end_station_id', 'bike_type']):
        return jsonify({'error': 'Missing required fields'}), 400
    
    if not current_user.is_authenticated:
        return jsonify({'error': 'Authentication required'}), 401
    
    start_id = data['start_station_id']
    end_id = data['end_station_id']
    bike_type = data['bike_type']
    
    # Check for active rental
    active_rental = Rental.query.filter_by(user_id=current_user.id, end_time=None).first()
    if active_rental:
        return jsonify({'error': 'You already have an active rental'}), 400
    
    # Find available bike
    bike = Bike.query.filter_by(
        station_id=start_id,
        type=bike_type,
        status='available'
    ).first()
    
    if not bike:
        return jsonify({'error': f'No {bike_type} bikes available at this station'}), 404
    
    # Get route and calculate price
    route_info = get_route_info(start_id, end_id)
    if not route_info:
        return jsonify({'error': 'No route found between stations'}), 404
    
    price = calculate_price(bike_type, route_info['distance_km'])
    
    # Create rental
    rental = Rental(
        user_id=current_user.id,
        bike_id=bike.id,
        start_station_id=start_id,
        end_station_id=end_id,
        distance_km=route_info['distance_km'],
        price=price
    )
    
    # Mark bike as rented
    bike.status = 'rented'
    bike.station_id = None
    
    db.session.add(rental)
    db.session.commit()
    
    return jsonify({
        'message': 'Bike rented successfully',
        'rental': rental.to_dict(),
        'route': route_info,
        'price': price
    }), 201


@app.route('/api/return', methods=['POST'])
def api_return():
    """API: Return a rented bike."""
    data = request.get_json()
    
    if 'rental_id' not in data:
        return jsonify({'error': 'Missing rental_id'}), 400
    
    if not current_user.is_authenticated:
        return jsonify({'error': 'Authentication required'}), 401
    
    rental = Rental.query.get_or_404(data['rental_id'])
    
    # Verify ownership
    if rental.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Check if already returned
    if rental.end_time:
        return jsonify({'error': 'Rental already completed'}), 400
    
    # Complete rental
    rental.end_time = datetime.utcnow()
    
    # Return bike to station
    bike = rental.bike
    bike.status = 'available'
    bike.station_id = rental.end_station_id
    
    db.session.commit()
    
    return jsonify({
        'message': 'Bike returned successfully',
        'rental': rental.to_dict()
    }), 200


@app.route('/api/me/rentals', methods=['GET'])
@login_required
def api_my_rentals():
    """API: Get current user's rentals."""
    rentals = Rental.query.filter_by(user_id=current_user.id).order_by(Rental.start_time.desc()).all()
    
    return jsonify({
        'rentals': [r.to_dict() for r in rentals]
    }), 200


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)
