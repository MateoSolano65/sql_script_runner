#!/usr/bin/env python3
"""
Script auxiliar para verificar drivers ODBC disponibles
"""

import pyodbc

print("=" * 80)
print("Verificando drivers ODBC disponibles...")
print("=" * 80)
print()

try:
    drivers = pyodbc.drivers()
    
    if not drivers:
        print("❌ No se encontraron drivers ODBC instalados")
        print()
        print("Por favor instala un driver ODBC para SQL Server:")
        print("- ODBC Driver 18 for SQL Server (recomendado)")
        print("- ODBC Driver 17 for SQL Server")
        print()
        print("Descarga: https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server")
    else:
        print(f"✓ Se encontraron {len(drivers)} driver(s) ODBC:")
        print()
        
        sql_server_drivers = []
        for driver in drivers:
            marker = ""
            if 'SQL Server' in driver or 'ODBC Driver' in driver:
                marker = " ← Recomendado para SQL Server"
                sql_server_drivers.append(driver)
            print(f"  - {driver}{marker}")
        
        print()
        
        if sql_server_drivers:
            print(f"✓ Drivers compatibles con SQL Server encontrados: {len(sql_server_drivers)}")
            print(f"  El script usará: {sql_server_drivers[0]}")
        else:
            print("⚠ No se encontraron drivers específicos para SQL Server")
            print("  Puede que necesites instalar 'ODBC Driver 17 for SQL Server' o 'ODBC Driver 18 for SQL Server'")
        
except Exception as e:
    print(f"❌ Error al verificar drivers: {e}")

print()
print("=" * 80)

