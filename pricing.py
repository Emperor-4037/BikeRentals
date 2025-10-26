"""
Pricing engine for the bike rental service.
Implements dynamic pricing based on bike type, distance, and time-of-day.
"""

from datetime import datetime


# Pricing constants
BASE_PRICE = 5.0  # Base price for any rental
PER_KM_RATE_NORMAL = 2.0  # Cost per km for normal bikes
PER_KM_RATE_ELECTRIC = 3.5  # Cost per km for electric bikes
PEAK_HOUR_MULTIPLIER = 1.25  # Multiplier during peak hours
OFF_PEAK_MULTIPLIER = 1.0  # Multiplier during off-peak hours

# Peak hours: 7:00-10:00 AM and 5:00-8:00 PM (17:00-20:00)
PEAK_HOURS = [
    (7, 10),   # Morning peak
    (17, 20)   # Evening peak
]


def is_peak_hour(timestamp=None):
    """
    Check if the given timestamp falls within peak hours.
    
    Args:
        timestamp: datetime object (defaults to current time)
    
    Returns:
        bool: True if peak hour, False otherwise
    """
    if timestamp is None:
        timestamp = datetime.now()
    
    hour = timestamp.hour
    
    for start_hour, end_hour in PEAK_HOURS:
        if start_hour <= hour < end_hour:
            return True
    
    return False


def get_time_multiplier(timestamp=None):
    """
    Get the pricing multiplier based on time-of-day.
    
    Args:
        timestamp: datetime object (defaults to current time)
    
    Returns:
        float: Time multiplier (1.25 for peak hours, 1.0 for off-peak)
    """
    if is_peak_hour(timestamp):
        return PEAK_HOUR_MULTIPLIER
    return OFF_PEAK_MULTIPLIER


def calculate_price(bike_type, distance_km, timestamp=None):
    """
    Calculate the rental price based on bike type, distance, and time.
    
    Formula: round((base_price + distance_cost) * time_multiplier, 2)
    
    Args:
        bike_type: 'electric' or 'normal'
        distance_km: Distance in kilometers
        timestamp: datetime object (defaults to current time)
    
    Returns:
        float: Total price rounded to 2 decimal places
    """
    # Determine per-km rate based on bike type
    if bike_type == 'electric':
        per_km_rate = PER_KM_RATE_ELECTRIC
    else:  # 'normal'
        per_km_rate = PER_KM_RATE_NORMAL
    
    # Calculate distance cost
    distance_cost = distance_km * per_km_rate
    
    # Get time multiplier
    time_multiplier = get_time_multiplier(timestamp)
    
    # Calculate final price
    price = (BASE_PRICE + distance_cost) * time_multiplier
    
    return round(price, 2)


def get_price_breakdown(bike_type, distance_km, timestamp=None):
    """
    Get a detailed breakdown of the pricing calculation.
    
    Args:
        bike_type: 'electric' or 'normal'
        distance_km: Distance in kilometers
        timestamp: datetime object (defaults to current time)
    
    Returns:
        dict: Detailed pricing breakdown
    """
    if timestamp is None:
        timestamp = datetime.now()
    
    # Determine per-km rate
    if bike_type == 'electric':
        per_km_rate = PER_KM_RATE_ELECTRIC
    else:
        per_km_rate = PER_KM_RATE_NORMAL
    
    distance_cost = distance_km * per_km_rate
    time_multiplier = get_time_multiplier(timestamp)
    is_peak = is_peak_hour(timestamp)
    
    subtotal = BASE_PRICE + distance_cost
    total = round(subtotal * time_multiplier, 2)
    
    return {
        'base_price': BASE_PRICE,
        'bike_type': bike_type,
        'per_km_rate': per_km_rate,
        'distance_km': round(distance_km, 2),
        'distance_cost': round(distance_cost, 2),
        'subtotal': round(subtotal, 2),
        'is_peak_hour': is_peak,
        'time_multiplier': time_multiplier,
        'total_price': total,
        'timestamp': timestamp.isoformat()
    }
