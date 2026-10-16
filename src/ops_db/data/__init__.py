"""Data package for Chilean data sources."""

from ops_db.data.chilean_data import (
    generate_customer_profile,
    get_random_region,
    get_random_commune,
    get_random_name,
    get_random_address,
    get_random_company_name,
    generate_chilean_rut,
    get_chilean_phone_number,
    get_regions_list,
    get_communes_by_region,
    is_valid_region,
    is_valid_commune,
    get_region_from_postal_code,
    get_full_address_data,
    CHILEAN_REGIONS,
    CHILEAN_CARRIERS,
    CHILEAN_COMPANY_PREFIXES,
    CHILEAN_COMPANY_SUFFIXES,
    CHILEAN_TECH_COMPANY_NAMES
)

__all__ = [
    'generate_customer_profile',
    'get_random_region',
    'get_random_commune',
    'get_random_name',
    'get_random_address',
    'get_random_company_name',
    'generate_chilean_rut',
    'get_chilean_phone_number',
    'get_regions_list',
    'get_communes_by_region',
    'is_valid_region',
    'is_valid_commune',
    'get_region_from_postal_code',
    'get_full_address_data',
    'CHILEAN_REGIONS',
    'CHILEAN_CARRIERS',
    'CHILEAN_COMPANY_PREFIXES',
    'CHILEAN_COMPANY_SUFFIXES',
    'CHILEAN_TECH_COMPANY_NAMES'
]
