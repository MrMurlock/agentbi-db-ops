"""Utility functions for data generation."""

import random
from datetime import datetime, timedelta
from typing import List, Tuple, Optional
import numpy as np


def calculate_rut_checksum(rut_number: int) -> int:
    """Calculate Chilean RUT checksum digit.

    Args:
        rut_number: RUT number without checksum

    Returns:
        Checksum digit (0-9, or 10 which becomes 'K')
    """
    multiplier = 2
    sum_total = 0
    
    while rut_number > 0:
        digit = rut_number % 10
        sum_total += digit * multiplier
        rut_number = rut_number // 10
        multiplier = multiplier + 1 if multiplier < 7 else 2
    
    remainder = 11 - (sum_total % 11)
    
    if remainder == 11:
        return 0
    elif remainder == 10:
        return 10  # Will be formatted as 'K'
    else:
        return remainder


def format_rut(rut_number: int, checksum: int) -> str:
    """Format RUT number with checksum.

    Args:
        rut_number: RUT number
        checksum: Checksum digit

    Returns:
        Formatted RUT string (e.g., "12.345.678-9" or "12.345.678-K")
    """
    # Format number with dots
    rut_str = f"{rut_number:,}".replace(',', '.')
    
    # Format checksum
    if checksum == 10:
        checksum_str = 'K'
    else:
        checksum_str = str(checksum)
    
    return f"{rut_str}-{checksum_str}"


def generate_rut() -> str:
    """Generate a random valid Chilean RUT.

    Returns:
        Formatted RUT string
    """
    # Generate random RUT number (between 1 million and 25 million)
    rut_number = random.randint(1000000, 25000000)
    checksum = calculate_rut_checksum(rut_number)
    return format_rut(rut_number, checksum)


def validate_rut(rut: str) -> bool:
    """Validate a Chilean RUT.

    Args:
        rut: RUT string to validate

    Returns:
        True if valid, False otherwise
    """
    try:
        # Remove dots and dash
        rut_clean = rut.replace('.', '').replace('-', '')
        
        if len(rut_clean) < 2:
            return False
        
        # Separate number and checksum
        checksum_char = rut_clean[-1].upper()
        rut_number_str = rut_clean[:-1]
        
        if not rut_number_str.isdigit():
            return False
        
        rut_number = int(rut_number_str)
        
        # Calculate expected checksum
        expected_checksum = calculate_rut_checksum(rut_number)
        
        # Convert expected checksum to character
        if expected_checksum == 10:
            expected_char = 'K'
        else:
            expected_char = str(expected_checksum)
        
        return checksum_char == expected_char
    except (ValueError, IndexError):
        return False


def is_business_day(date: datetime) -> bool:
    """Check if a date is a business day (Monday-Friday, not holiday).

    Args:
        date: Date to check

    Returns:
        True if business day, False otherwise
    """
    # Check if weekend
    if date.weekday() >= 5:  # Saturday=5, Sunday=6
        return False
    
    # Check holidays (loaded from config)
    from ops_db.config import CHILEAN_HOLIDAYS
    
    for month, day in CHILEAN_HOLIDAYS:
        if date.month == month and date.day == day:
            return False
    
    return True


def get_next_business_day(date: datetime, days: int = 1) -> datetime:
    """Get the next business day after adding specified days.

    Args:
        date: Starting date
        days: Number of days to add

    Returns:
        Next business day
    """
    current_date = date
    days_added = 0
    
    while days_added < days:
        current_date += timedelta(days=1)
        if is_business_day(current_date):
            days_added += 1
    
    return current_date


def calculate_seasonal_multiplier(date: datetime) -> float:
    """Calculate seasonal sales multiplier for a given date.

    Args:
        date: Date to calculate multiplier for

    Returns:
        Seasonal multiplier (e.g., 1.3 = 30% higher sales)
    """
    from ops_db.config import SEASONAL_MULTIPLIERS, CHILEAN_HOLIDAYS, HOLIDAY_MULTIPLIER
    
    # Get base seasonal multiplier
    month_multiplier = SEASONAL_MULTIPLIERS.get(date.month, 1.0)
    
    # Check if it's a holiday
    for month, day in CHILEAN_HOLIDAYS:
        if date.month == month and date.day == day:
            return month_multiplier * HOLIDAY_MULTIPLIER
    
    return month_multiplier


def calculate_growth_multiplier(date: datetime, start_date: datetime) -> float:
    """Calculate growth multiplier based on time elapsed.

    Args:
        date: Current date
        start_date: Start date of the period

    Returns:
        Growth multiplier based on monthly growth rate
    """
    from ops_db.config import GROWTH_RATE
    
    months_elapsed = (date.year - start_date.year) * 12 + (date.month - start_date.month)
    return 1 + (months_elapsed * GROWTH_RATE)


def generate_daily_order_target(
    base_daily_orders: float,
    date: datetime,
    start_date: datetime,
    anomalies: Optional[List[dict]] = None
) -> int:
    """Generate target number of orders for a specific day.

    Args:
        base_daily_orders: Base number of orders per day
        date: Date to generate target for
        start_date: Start date of the period
        anomalies: List of active anomalies

    Returns:
        Target number of orders for the day
    """
    # Apply seasonal multiplier
    seasonal_mult = calculate_seasonal_multiplier(date)
    
    # Apply growth multiplier
    growth_mult = calculate_growth_multiplier(date, start_date)
    
    # Apply anomaly multipliers
    anomaly_mult = 1.0
    if anomalies:
        for anomaly in anomalies:
            if anomaly['start_date'] <= date <= anomaly['end_date']:
                anomaly_mult *= anomaly['multiplier']
    
    # Calculate target
    target = base_daily_orders * seasonal_mult * growth_mult * anomaly_mult
    
    # Add some randomness (±20%)
    randomness = random.uniform(0.8, 1.2)
    
    return max(0, int(target * randomness))


def weighted_choice(choices: dict) -> str:
    """Make a weighted random choice from a dictionary.

    Args:
        choices: Dictionary of {choice: weight}

    Returns:
        Selected choice
    """
    choices_list = list(choices.items())
    choices_, weights = zip(*choices_list)
    return random.choices(choices_, weights=weights, k=1)[0]


def generate_delivery_time(region: str) -> int:
    """Generate delivery time in days based on region.

    Args:
        region: Region name

    Returns:
        Delivery time in days
    """
    from ops_db.config import DELIVERY_TIME_DAYS
    
    # Try to match region
    for key, (min_days, max_days) in DELIVERY_TIME_DAYS.items():
        if key.lower() in region.lower():
            return random.randint(min_days, max_days)
    
    # Default to "Other"
    return random.randint(*DELIVERY_TIME_DAYS['Other'])


def format_chilean_phone() -> str:
    """Generate a random Chilean phone number.

    Returns:
        Formatted Chilean phone number
    """
    # Chilean mobile: +56 9 XXXX XXXX
    area_code = random.choice(['9'])  # Mobile prefix
    number = random.randint(10000000, 99999999)
    return f"+56 {area_code} {number:,}".replace(',', ' ')


def calculate_gross_margin(price: float, cost: float) -> float:
    """Calculate gross margin percentage.

    Args:
        price: Selling price
        cost: Cost price

    Returns:
        Gross margin as percentage (0-100)
    """
    if price == 0:
        return 0.0
    return ((price - cost) / price) * 100


def apply_anomaly(
    date: datetime,
    anomalies: List[dict],
    anomaly_config: dict
) -> Optional[dict]:
    """Generate and apply an anomaly for a specific date.

    Args:
        date: Date to potentially apply anomaly
        anomalies: List of existing anomalies
        anomaly_config: Anomaly configuration from config

    Returns:
        New anomaly dict if generated, None otherwise
    """
    from ops_db.config import ANOMALY_PROBABILITY
    
    # Check if we should generate an anomaly
    if random.random() > ANOMALY_PROBABILITY:
        return None
    
    # Select anomaly type
    anomaly_type = weighted_choice(
        {k: v['probability'] for k, v in anomaly_config.items()}
    )
    
    config = anomaly_config[anomaly_type]
    
    # Generate anomaly parameters
    multiplier = random.uniform(*config['multiplier_range'])
    duration = random.randint(*config['duration_days'])
    
    anomaly = {
        'type': anomaly_type,
        'start_date': date,
        'end_date': date + timedelta(days=duration),
        'multiplier': multiplier
    }
    
    anomalies.append(anomaly)
    return anomaly


def clean_old_anomalies(anomalies: List[dict], current_date: datetime) -> None:
    """Remove anomalies that have ended.

    Args:
        anomalies: List of anomalies
        current_date: Current date
    """
    anomalies[:] = [a for a in anomalies if a['end_date'] >= current_date]


def generate_order_number(prefix: str = 'ORD') -> str:
    """Generate a unique order number.

    Args:
        prefix: Order number prefix

    Returns:
        Order number string
    """
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_suffix = random.randint(1000, 9999)
    return f"{prefix}-{timestamp}-{random_suffix}"


def generate_tracking_number(carrier: str) -> str:
    """Generate a tracking number for shipment.

    Args:
        carrier: Carrier name

    Returns:
        Tracking number string
    """
    carrier_code = carrier[:3].upper()
    timestamp = datetime.now().strftime('%Y%m%d')
    random_suffix = ''.join(random.choices('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ', k=8))
    return f"{carrier_code}-{timestamp}-{random_suffix}"


def clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp a value between min and max.

    Args:
        value: Value to clamp
        min_val: Minimum value
        max_val: Maximum value

    Returns:
        Clamped value
    """
    return max(min_val, min(value, max_val))


def normalize_distribution(values: List[float]) -> List[float]:
    """Normalize a list of values to sum to 1.

    Args:
        values: List of values

    Returns:
        Normalized list
    """
    total = sum(values)
    if total == 0:
        return values
    return [v / total for v in values]


def generate_price_with_tax(base_price: float, tax_rate: float) -> Tuple[float, float]:
    """Calculate price components with tax.

    Args:
        base_price: Base price before tax
        tax_rate: Tax rate (e.g., 0.19 for 19%)

    Returns:
        Tuple of (tax_amount, total_price)
    """
    tax_amount = base_price * tax_rate
    total_price = base_price + tax_amount
    return tax_amount, total_price


def is_leap_year(year: int) -> bool:
    """Check if a year is a leap year.

    Args:
        year: Year to check

    Returns:
        True if leap year, False otherwise
    """
    if year % 4 != 0:
        return False
    elif year % 100 != 0:
        return True
    else:
        return year % 400 == 0


def days_in_month(year: int, month: int) -> int:
    """Get number of days in a month.

    Args:
        year: Year
        month: Month (1-12)

    Returns:
        Number of days in the month
    """
    if month == 2:
        return 29 if is_leap_year(year) else 28
    elif month in [4, 6, 9, 11]:
        return 30
    else:
        return 31
