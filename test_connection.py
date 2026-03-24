#!/usr/bin/env python3
"""
Script de prueba para verificar la normalización de la cadena de conexión
"""

import re
import config

def normalize_connection_string(connection_string: str) -> str:
    """
    Normaliza la cadena de conexión para compatibilidad con ODBC Driver 17/18.
    """
    normalized = connection_string
    
    # Reemplazar Encrypt=True por Encrypt=yes (con o sin espacios, case insensitive)
    normalized = re.sub(r'Encrypt\s*=\s*True', 'Encrypt=yes', normalized, flags=re.IGNORECASE)
    normalized = re.sub(r'Encrypt\s*=\s*False', 'Encrypt=no', normalized, flags=re.IGNORECASE)
    
    # También normalizar TrustServerCertificate si está presente
    normalized = re.sub(r'TrustServerCertificate\s*=\s*True', 'TrustServerCertificate=yes', normalized, flags=re.IGNORECASE)
    normalized = re.sub(r'TrustServerCertificate\s*=\s*False', 'TrustServerCertificate=no', normalized, flags=re.IGNORECASE)
    
    return normalized

# Obtener la cadena de conexión
conn_str = config.get_connection_string()
print("Cadena original:")
print(conn_str)
print()

# Normalizar
normalized = normalize_connection_string(conn_str)
print("Cadena normalizada:")
print(normalized)
print()

# Verificar si Encrypt fue cambiado
if 'Encrypt=yes' in normalized or 'Encrypt=YES' in normalized:
    print("✓ Encrypt fue normalizado correctamente a 'yes'")
elif 'Encrypt=True' in normalized or 'Encrypt=TRUE' in normalized:
    print("✗ Encrypt NO fue normalizado (sigue siendo True)")
else:
    print("? No se encontró Encrypt en la cadena")

