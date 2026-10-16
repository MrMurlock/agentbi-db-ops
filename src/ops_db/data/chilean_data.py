"""Chilean data sources for realistic context."""

import random
from typing import List, Dict, Tuple
from faker import Faker

# Initialize Faker with Spanish locale for Chilean context
fake = Faker('es_CL')

# ============================================================
# CHILEAN REGIONS AND COMMUNES
# ============================================================

CHILEAN_REGIONS = {
    'Región de Arica y Parinacota': ['Arica', 'Camarones', 'Putre'],
    'Región de Tarapacá': ['Iquique', 'Alto Hospicio', 'Pozo Almonte', 'Camiña'],
    'Región de Antofagasta': ['Antofagasta', 'Mejillones', 'Calama', 'Tocopilla', 'María Elena'],
    'Región de Atacama': ['Copiapó', 'Vallenar', 'Caldera', 'Chañaral'],
    'Región de Coquimbo': ['La Serena', 'Coquimbo', 'Ovalle', 'Illapel', 'Los Vilos'],
    'Región de Valparaíso': ['Valparaíso', 'Viña del Mar', 'Concón', 'Quintero', 'San Antonio', 'Quillota', 'Los Andes'],
    'Región Metropolitana': ['Santiago', 'Providencia', 'Las Condes', 'Vitacura', 'Lo Barnechea', 'Ñuñoa', 'La Reina', 'Macul', 'Peñalolén', 'La Florida', 'Maipú', 'Estación Central', 'San Miguel', 'Independencia', 'Recoleta', 'Huechuraba', 'Cerrillos', 'El Bosque', 'San Joaquín', 'La Granja', 'La Cisterna', 'San Ramón', 'Lo Espejo', 'Pedro Aguirre Cerda', 'Renca', 'Quilicura', 'Puente Alto'],
    'Región del Libertador General Bernardo O\'Higgins': ['Rancagua', 'San Fernando', 'Santa Cruz', 'Machalí', 'Codegua'],
    'Región del Maule': ['Talca', 'Curicó', 'Linares', 'San Javier', 'Constitución'],
    'Región del Ñuble': ['Chillán', 'Chillán Viejo', 'Coelemu', 'Cobquecura', 'Quirihue'],
    'Región del Biobío': ['Concepción', 'Talcahuano', 'Hualpén', 'San Pedro de la Paz', 'Chiguayante', 'Los Ángeles', 'Coronel', 'Penco', 'Tomé', 'Lebu', 'Arauco'],
    'Región de La Araucanía': ['Temuco', 'Villarrica', 'Pucón', 'Angol', 'Lautaro'],
    'Región de Los Ríos': ['Valdivia', 'Río Bueno', 'La Unión', 'Paillaco'],
    'Región de Los Lagos': ['Puerto Montt', 'Puerto Varas', 'Castro', 'Osorno', 'Ancud', 'Quellón'],
    'Región de Aysén del General Carlos Ibáñez del Campo': ['Coyhaique', 'Puerto Aysén'],
    'Región de Magallanes y de la Antártica Chilena': ['Punta Arenas', 'Puerto Natales', 'Porvenir']
}

# Population weights for more realistic distribution
REGION_POPULATION_WEIGHTS = {
    'Región Metropolitana': 0.40,      # 40% of population
    'Región de Valparaíso': 0.10,     # 10%
    'Región del Biobío': 0.09,        # 9%
    'Región del Maule': 0.06,         # 6%
    'Región de La Araucanía': 0.05,    # 5%
    'Región de Los Lagos': 0.05,       # 5%
    'Región de Antofagasta': 0.04,    # 4%
    'Región de Coquimbo': 0.04,       # 4%
    'Región de Atacama': 0.03,        # 3%
    'Región del Libertador General Bernardo O\'Higgins': 0.03,  # 3%
    'Región de Los Ríos': 0.02,       # 2%
    'Región de Tarapacá': 0.02,       # 2%
    'Región de Arica y Parinacota': 0.01,  # 1%
    'Región del Ñuble': 0.01,         # 1%
    'Región de Aysén del General Carlos Ibáñez del Campo': 0.01,  # 1%
    'Región de Magallanes y de la Antártica Chilena': 0.01  # 1%
}

# ============================================================
# CHILEAN FIRST NAMES
# ============================================================

CHILEAN_FIRST_NAMES_MALE = [
    'José', 'Juan', 'Carlos', 'Luis', 'Miguel', 'Francisco', 'Javier', 'Pedro', 'Manuel', 'Antonio',
    'Roberto', 'Fernando', 'Ricardo', 'Jorge', 'Raúl', 'Alberto', 'Sergio', 'Gabriel', 'Daniel', 'Andrés',
    'Patricio', 'Claudio', 'Rodrigo', 'Gonzalo', 'Matías', 'Nicolás', 'Cristóbal', 'Diego', 'Sebastián', 'Vicente',
    'Tomás', 'Benjamín', 'Martín', 'Lucas', 'Emiliano', 'Joaquín', 'Facundo', 'Ignacio', 'Alejandro', 'Maximiliano',
    'Bruno', 'Leonardo', 'Dante', 'Oliver', 'Liam', 'Noah', 'Lucas', 'Thiago', 'Agustín', 'Bautista'
]

CHILEAN_FIRST_NAMES_FEMALE = [
    'María', 'Ana', 'Carmen', 'Rosa', 'María José', 'Francisca', 'Paula', 'Daniela', 'Camila', 'Sofía',
    'Valentina', 'Constanza', 'Josefa', 'Isidora', 'Antonia', 'Florencia', 'Martina', 'Emilia', 'Victoria', 'Ignacia',
    'Catalina', 'Mía', 'Amanda', 'Julia', 'Elena', 'Sara', 'Emma', 'Lucía', 'María Fernanda', 'María Jesús',
    'Paz', 'Renata', 'Rebeca', 'Clara', 'Sofía', 'Isabella', 'Valeria', 'Ximena', 'Pilar', 'Mercedes',
    'Beatriz', 'Teresa', 'Luisa', 'Eugenia', 'Adriana', 'Verónica', 'Patricia', 'Mónica', 'Cecilia', 'Andrea'
]

# ============================================================
# CHILEAN LAST NAMES
# ============================================================

CHILEAN_LAST_NAMES = [
    'González', 'Rodríguez', 'Pérez', 'Fernández', 'López', 'García', 'Martínez', 'Sánchez', 'Romero',
    'Díaz', 'Hernández', 'Morales', 'Muñoz', 'Rojas', 'Torres', 'Silva', 'Rivera', 'Flores', 'Ramírez',
    'Acuña', 'Castro', 'Vargas', 'Mendoza', 'Vera', 'Soto', 'Lara', 'Cortés', 'Álvarez', 'Herrera',
    'Reyes', 'Jiménez', 'Ruiz', 'Ortega', 'Cruz', 'Núñez', 'Fuentes', 'Delgado', 'Medina', 'Castillo',
    'Ortiz', 'Ramos', 'Gil', 'Molina', 'Suárez', 'Morán', 'Guerrero', 'Ocampo', 'Rubio', 'Gutiérrez',
    'Benítez', 'Flores', 'Marín', 'Peña', 'Cabrera', 'Leon', 'Espinosa', 'Ríos', 'Moya', 'Castro',
    'Sandoval', 'Paredes', 'Bravo', 'Salazar', 'Rojas', 'Vargas', 'Valenzuela', 'Araya', 'Valdés', 'Ferrari'
]

# ============================================================
# CHILEAN STREET NAMES
# ============================================================

CHILEAN_STREET_TYPES = ['Avenida', 'Calle', 'Pasaje', 'Cerro', 'Camino', 'Diagonal']

CHILEAN_STREET_NAMES = [
    'Bernardo O\'Higgins', 'Arturo Prat', 'Manuel Rodríguez', 'Baquedano', ' Bulnes', 'Santo Domingo',
    'Estado', 'Bandera', 'Ahumada', 'San Antonio', 'Independencia', 'Recoleta', 'Matucana', 'Alameda',
    'Providencia', 'Las Condes', 'Vitacura', 'Kennedy', 'Irarrazaval', 'Grecia', 'Portales', 'Tobalaba',
    'Los Leones', 'Américo Vespucio', 'Departamental', 'Santa Rosa', 'Gran Avenida', 'Vicuña Mackenna',
    'Plaza', 'Condell', 'Paseo Ahumada', 'Huerfanos', 'Monjitas', 'Agustinas', 'Teatinos', 'Miraflores',
    'Mac Iver', 'San Martín', 'Diego Portales', 'Iglesia', 'Catedral', 'San Pablo', 'General Velásquez',
    'Exposición', 'Mapocho', 'René Schneider', 'Blanco Encalada', 'Barros Arana', 'Santa María'
]

# ============================================================
# CHILEAN COMPANY NAMES
# ============================================================

CHILEAN_COMPANY_PREFIXES = [
    'Empresa', 'Compañía', 'Sociedad', 'Importadora', 'Distribuidora', 'Comercial', 'Tecnología',
    'Soluciones', 'Sistemas', 'Servicios', 'Industrial', 'Global', 'Nacional', 'Chilena'
]

CHILEAN_COMPANY_SUFFIXES = [
    'Ltda.', 'S.A.', 'e Hijos', 'y Cía.', 'SpA', 'Chile', 'SACI', 'y Asociados'
]

CHILEAN_TECH_COMPANY_NAMES = [
    'TechChile', 'DigitalSur', 'AndesTech', 'PacificTech', 'SistemaChile', 'InfoSur',
    'NorteDigital', 'CentralTech', 'SurComputación', 'LatinoSystems', 'ChileComputers',
    'PacíficoDigital', 'AndesComputers', 'SurElectrónica', 'NorteTech', 'ChileByte'
]

# ============================================================
# CHILEAN POSTAL CODES
# ============================================================

# Chilean postal codes are 7 digits: XX-XXXX
# First 2 digits indicate region
REGION_POSTAL_PREFIXES = {
    'Región de Arica y Parinacota': '11',
    'Región de Tarapacá': '12',
    'Región de Antofagasta': '13',
    'Región de Atacama': '14',
    'Región de Coquimbo': '15',
    'Región de Valparaíso': '16',
    'Región Metropolitana': '17',
    'Región del Libertador General Bernardo O\'Higgins': '18',
    'Región del Maule': '19',
    'Región del Ñuble': '20',
    'Región del Biobío': '21',
    'Región de La Araucanía': '22',
    'Región de Los Ríos': '23',
    'Región de Los Lagos': '24',
    'Región de Aysén del General Carlos Ibáñez del Campo': '25',
    'Región de Magallanes y de la Antártica Chilena': '26'
}

# ============================================================
# CHILEAN SHIPPING CARRIERS
# ============================================================

CHILEAN_CARRIERS = [
    'Correos de Chile',
    'Starken',
    'Bluexpress',
    'Chilexpress',
    'FedEx Chile',
    'DHL Chile'
]

# Export at module level for easy access
__all__ = [
    'CHILEAN_REGIONS',
    'CHILEAN_CARRIERS',
    'REGION_POPULATION_WEIGHTS',
    'REGION_POSTAL_PREFIXES',
    'CHILEAN_FIRST_NAMES_MALE',
    'CHILEAN_FIRST_NAMES_FEMALE',
    'CHILEAN_LAST_NAMES',
    'CHILEAN_STREET_TYPES',
    'CHILEAN_STREET_NAMES',
    'CHILEAN_COMPANY_PREFIXES',
    'CHILEAN_COMPANY_SUFFIXES',
    'CHILEAN_TECH_COMPANY_NAMES'
]


def get_random_region() -> str:
    """Get a random Chilean region weighted by population.

    Returns:
        Region name
    """
    regions = list(REGION_POPULATION_WEIGHTS.keys())
    weights = list(REGION_POPULATION_WEIGHTS.values())
    return random.choices(regions, weights=weights, k=1)[0]


def get_random_commune(region: str) -> str:
    """Get a random commune from a specific region.

    Args:
        region: Region name

    Returns:
        Commune name
    """
    communes = CHILEAN_REGIONS.get(region, ['Santiago'])
    return random.choice(communes)


def get_random_name(gender: str = 'random') -> Tuple[str, str]:
    """Generate a random Chilean name.

    Args:
        gender: 'male', 'female', or 'random'

    Returns:
        Tuple of (first_name, last_name)
    """
    if gender == 'random':
        gender = random.choice(['male', 'female'])
    
    if gender == 'male':
        first_name = random.choice(CHILEAN_FIRST_NAMES_MALE)
    else:
        first_name = random.choice(CHILEAN_FIRST_NAMES_FEMALE)
    
    # Chilean people typically have two last names (paternal + maternal)
    last_name1 = random.choice(CHILEAN_LAST_NAMES)
    last_name2 = random.choice(CHILEAN_LAST_NAMES)
    
    return first_name, f"{last_name1} {last_name2}"


def get_random_address(region: str = None, commune: str = None) -> Dict[str, str]:
    """Generate a random Chilean address.

    Args:
        region: Optional region name
        commune: Optional commune name

    Returns:
        Dictionary with address components
    """
    if region is None:
        region = get_random_region()
    
    if commune is None:
        commune = get_random_commune(region)
    
    street_type = random.choice(CHILEAN_STREET_TYPES)
    street_name = random.choice(CHILEAN_STREET_NAMES)
    number = random.randint(100, 9999)
    apartment = f"Depto {random.randint(1, 999)}" if random.random() > 0.7 else ""
    
    address = f"{street_type} {street_name} {number}"
    if apartment:
        address += f", {apartment}"
    
    postal_code = generate_postal_code(region)
    
    return {
        'address': address,
        'commune': commune,
        'city': commune,  # In Chile, commune often serves as city
        'region': region,
        'postal_code': postal_code,
        'country': 'Chile'
    }


def generate_postal_code(region: str) -> str:
    """Generate a Chilean postal code for a region.

    Args:
        region: Region name

    Returns:
        Postal code in format XX-XXXX
    """
    prefix = REGION_POSTAL_PREFIXES.get(region, '17')  # Default to Santiago
    suffix = random.randint(1000, 9999)
    return f"{prefix}-{suffix}"


def get_random_company_name(tech_related: bool = True) -> str:
    """Generate a random Chilean company name.

    Args:
        tech_related: Whether to generate tech-related names

    Returns:
        Company name
    """
    if tech_related:
        base_name = random.choice(CHILEAN_TECH_COMPANY_NAMES)
        suffix = random.choice(CHILEAN_COMPANY_SUFFIXES)
        return f"{base_name} {suffix}"
    else:
        prefix = random.choice(CHILEAN_COMPANY_PREFIXES)
        base_name = random.choice(CHILEAN_STREET_NAMES[:10])  # Use some street names as company names
        suffix = random.choice(CHILEAN_COMPANY_SUFFIXES)
        return f"{prefix} {base_name} {suffix}"


def get_chilean_faker() -> Faker:
    """Get a Faker instance configured for Chile.

    Returns:
        Faker instance with Spanish/Chilean locale
    """
    return fake


def generate_chilean_rut() -> str:
    """Generate a random valid Chilean RUT.

    Returns:
        Formatted RUT string
    """
    import random
    
    # Generate random RUT number (between 1 million and 25 million)
    rut_number = random.randint(1000000, 25000000)
    original_number = rut_number  # Keep original for formatting
    
    # Calculate checksum
    multiplier = 2
    sum_total = 0
    
    while rut_number > 0:
        digit = rut_number % 10
        sum_total += digit * multiplier
        rut_number = rut_number // 10
        multiplier = multiplier + 1 if multiplier < 7 else 2
    
    remainder = 11 - (sum_total % 11)
    
    if remainder == 11:
        checksum = 0
    elif remainder == 10:
        checksum = 10  # Will be formatted as 'K'
    else:
        checksum = remainder
    
    # Format with dots using the original number
    rut_str = f"{original_number:,}".replace(',', '.')
    
    # Format checksum
    if checksum == 10:
        checksum_str = 'K'
    else:
        checksum_str = str(checksum)
    
    return f"{rut_str}-{checksum_str}"


def get_chilean_phone_number() -> str:
    """Generate a Chilean phone number.

    Returns:
        Chilean phone number
    """
    from ops_db.utils import format_chilean_phone
    return format_chilean_phone()


def get_regions_list() -> List[str]:
    """Get list of all Chilean regions.

    Returns:
        List of region names
    """
    return list(CHILEAN_REGIONS.keys())


def get_communes_by_region(region: str) -> List[str]:
    """Get list of communes for a specific region.

    Args:
        region: Region name

    Returns:
        List of commune names
    """
    return CHILEAN_REGIONS.get(region, [])


def is_valid_region(region: str) -> bool:
    """Check if a region name is valid.

    Args:
        region: Region name to check

    Returns:
        True if valid, False otherwise
    """
    return region in CHILEAN_REGIONS


def is_valid_commune(commune: str, region: str = None) -> bool:
    """Check if a commune name is valid.

    Args:
        commune: Commune name to check
        region: Optional region to check in

    Returns:
        True if valid, False otherwise
    """
    if region:
        communes = CHILEAN_REGIONS.get(region, [])
        return commune in communes
    else:
        return any(commune in communes for communes in CHILEAN_REGIONS.values())


def get_region_from_postal_code(postal_code: str) -> str:
    """Get region from postal code.

    Args:
        postal_code: Postal code in format XX-XXXX

    Returns:
        Region name
    """
    prefix = postal_code.split('-')[0] if '-' in postal_code else postal_code[:2]
    
    for region, region_prefix in REGION_POSTAL_PREFIXES.items():
        if region_prefix == prefix:
            return region
    
    return 'Región Metropolitana'  # Default


def get_full_address_data() -> Dict[str, str]:
    """Generate complete address data for a customer.

    Returns:
        Dictionary with all address fields
    """
    region = get_random_region()
    commune = get_random_commune(region)
    address_data = get_random_address(region, commune)
    
    return {
        'address': address_data['address'],
        'commune': address_data['commune'],
        'city': address_data['city'],
        'region': address_data['region'],
        'postal_code': address_data['postal_code'],
        'country': address_data['country']
    }


def generate_customer_profile() -> Dict[str, str]:
    """Generate a complete customer profile.

    Returns:
        Dictionary with customer data
    """
    gender = random.choice(['male', 'female'])
    first_name, last_name = get_random_name(gender)
    
    address_data = get_full_address_data()
    
    return {
        'first_name': first_name,
        'last_name': last_name,
        'tax_id': generate_chilean_rut(),
        'email': fake.email(),
        'phone': get_chilean_phone_number(),
        **address_data
    }
