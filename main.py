#!/usr/bin/env python3
"""
Ejecutor de Scripts SQL ordenados por fecha
Ejecuta scripts SQL en orden cronológico basado en la fecha en el nombre del archivo.
"""

import os
import re
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Tuple, Optional
import pyodbc
from dotenv import load_dotenv
import logging
import config

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('script_execution.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Cargar variables de entorno
load_dotenv()


class SQLScriptRunner:
    """Clase para ejecutar scripts SQL en orden de fecha."""
    
    def __init__(self, connection_string: str, scripts_directory: str):
        """
        Inicializa el ejecutor de scripts.
        
        Args:
            connection_string: Cadena de conexión a SQL Server
            scripts_directory: Directorio donde se encuentran los scripts SQL
        """
        self.connection_string = connection_string
        self.scripts_directory = Path(scripts_directory)
        self.connection = None
        
    @staticmethod
    def find_odbc_driver() -> Optional[str]:
        """
        Encuentra un driver ODBC disponible para SQL Server.
        
        Returns:
            Nombre del driver encontrado o None si no hay ninguno disponible
        """
        # Lista de drivers a probar en orden de preferencia
        preferred_drivers = [
            'ODBC Driver 18 for SQL Server',
            'ODBC Driver 17 for SQL Server',
            'ODBC Driver 13 for SQL Server',
            'SQL Server Native Client 11.0',
            'SQL Server',
        ]
        
        try:
            # Obtener lista de drivers disponibles
            available_drivers = [driver for driver in pyodbc.drivers()]
            logger.debug(f"Drivers ODBC disponibles: {', '.join(available_drivers)}")
            
            # Buscar un driver preferido que esté disponible
            for driver in preferred_drivers:
                if driver in available_drivers:
                    logger.info(f"Driver ODBC seleccionado: {driver}")
                    return driver
            
            # Si no encontramos uno preferido, usar el primero disponible que contenga "SQL Server"
            for driver in available_drivers:
                if 'SQL Server' in driver or 'ODBC Driver' in driver:
                    logger.info(f"Driver ODBC seleccionado: {driver}")
                    return driver
            
            # Si no hay ninguno, mostrar todos los disponibles
            logger.error("No se encontró un driver ODBC para SQL Server")
            logger.error(f"Drivers disponibles: {', '.join(available_drivers) if available_drivers else 'Ninguno'}")
            return None
            
        except Exception as e:
            logger.error(f"Error al buscar drivers ODBC: {e}")
            return None
    
    def normalize_connection_string(self, connection_string: str) -> str:
        """
        Normaliza la cadena de conexión para compatibilidad con ODBC Driver 18.
        
        Args:
            connection_string: Cadena de conexión original
            
        Returns:
            Cadena de conexión normalizada
        """
        normalized = connection_string
        
        # Normalizar nombres de atributos al formato estándar de ODBC
        normalized = re.sub(r'User\s+Id\s*=', 'UID=', normalized, flags=re.IGNORECASE)
        normalized = re.sub(r'Password\s*=', 'PWD=', normalized, flags=re.IGNORECASE)
        
        # Normalizar booleanos (True/False -> yes/no)
        normalized = re.sub(r'Encrypt\s*=\s*True\s*(?=;|$)', 'Encrypt=yes', normalized, flags=re.IGNORECASE)
        normalized = re.sub(r'Encrypt\s*=\s*False\s*(?=;|$)', 'Encrypt=no', normalized, flags=re.IGNORECASE)
        normalized = re.sub(r'TrustServerCertificate\s*=\s*True\s*(?=;|$)', 'TrustServerCertificate=yes', normalized, flags=re.IGNORECASE)
        normalized = re.sub(r'TrustServerCertificate\s*=\s*False\s*(?=;|$)', 'TrustServerCertificate=no', normalized, flags=re.IGNORECASE)
        
        # Limpiar punto y coma duplicados al final
        normalized = normalized.rstrip(';')
        if not normalized.endswith(';'):
            normalized += ';'
        
        logger.debug(f"Cadena normalizada: {normalized.replace('PWD=', 'PWD=***')[:100]}")
        
        return normalized
    
    def build_connection_string(self) -> str:
        """
        Construye la cadena de conexión completa con el driver ODBC.
        
        Returns:
            Cadena de conexión completa con driver
        """
        # Normalizar la cadena de conexión primero
        normalized_connection = self.normalize_connection_string(self.connection_string)
        
        # Verificar si ya tiene Driver especificado
        if 'Driver=' in normalized_connection or 'DRIVER=' in normalized_connection:
            logger.debug("La cadena de conexión ya incluye un driver")
            return normalized_connection
        
        # Buscar driver disponible
        driver = self.find_odbc_driver()
        if not driver:
            raise Exception(
                "No se encontró un driver ODBC para SQL Server. "
                "Por favor instala 'ODBC Driver 18 for SQL Server'. "
                "Descarga: https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server"
            )
        
        # Agregar el driver a la cadena de conexión
        driver_escaped = driver.replace(';', '')
        connection_string_with_driver = f"Driver={{{driver_escaped}}};{normalized_connection}"
        
        return connection_string_with_driver
        
    def connect(self):
        """Establece conexión con la base de datos."""
        try:
            # Construir cadena de conexión con driver
            full_connection_string = self.build_connection_string()
            
            # Log de la cadena de conexión (sin password)
            safe_connection_string = full_connection_string.replace('PWD=', 'PWD=***')[:150]
            logger.info(f"Intentando conectar: {safe_connection_string}...")
            
            self.connection = pyodbc.connect(full_connection_string, autocommit=False)
            logger.info("Conexión a la base de datos establecida correctamente")
        except Exception as e:
            logger.error(f"Error al conectar a la base de datos: {e}")
            raise
    
    def close(self):
        """Cierra la conexión con la base de datos."""
        if self.connection:
            self.connection.close()
            logger.info("Conexión cerrada")
    
    
    def extract_date_from_filename(self, filename: str) -> Optional[datetime]:
        """
        Extrae la fecha del nombre del archivo.
        
        Formatos soportados:
        - YYYYMMDD_HHMM_nombre.sql
        - YYYYMMDD_nombre.sql
        
        Args:
            filename: Nombre del archivo
            
        Returns:
            datetime si se encuentra fecha, None en caso contrario
        """
        # Patrón para YYYYMMDD_HHMM o YYYYMMDD
        patterns = [
            r'(\d{8})_(\d{4})',  # YYYYMMDD_HHMM
            r'(\d{8})',          # YYYYMMDD
        ]
        
        for pattern in patterns:
            match = re.search(pattern, filename)
            if match:
                try:
                    date_str = match.group(1)
                    time_str = match.group(2) if len(match.groups()) > 1 else None
                    
                    if time_str:
                        # Formato: YYYYMMDD_HHMM
                        date_obj = datetime.strptime(f"{date_str}_{time_str}", "%Y%m%d_%H%M")
                    else:
                        # Formato: YYYYMMDD (hora 00:00)
                        date_obj = datetime.strptime(date_str, "%Y%m%d")
                    
                    return date_obj
                except ValueError as e:
                    logger.warning(f"No se pudo parsear la fecha del archivo {filename}: {e}")
                    return None
        
        return None
    
    def find_sql_scripts(self) -> List[Tuple[datetime, Path]]:
        """
        Encuentra todos los scripts SQL con fecha en el nombre.
        
        Returns:
            Lista de tuplas (fecha, ruta_del_archivo) ordenadas por fecha
        """
        scripts = []
        
        # Buscar recursivamente todos los archivos .sql
        for sql_file in self.scripts_directory.rglob("*.sql"):
            date = self.extract_date_from_filename(sql_file.name)
            if date:
                scripts.append((date, sql_file))
                logger.debug(f"Script encontrado: {sql_file.name} - Fecha: {date}")
            else:
                logger.debug(f"Script sin fecha ignorado: {sql_file.name}")
        
        # Ordenar por fecha
        scripts.sort(key=lambda x: x[0])
        
        return scripts

    def read_sql_file(self, file_path: Path) -> str:
        """
        Lee el contenido de un archivo SQL detectando automáticamente la codificación.

        Args:
            file_path: Ruta del archivo

        Returns:
            Contenido del archivo como string
        """
        encodings = ['utf-8-sig', 'utf-8', 'utf-16', 'cp1252', 'iso-8859-1']

        last_error = None
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                content = content.lstrip('\ufeff')
                logger.debug(f"Archivo {file_path.name} leído con codificación {encoding}")
                return content
            except Exception as e:
                last_error = e
                continue

        logger.error(f"Error al leer {file_path}: {last_error}")
        raise last_error

    def split_sql_script(self, script_content: str) -> List[str]:
        """
        Divide el script SQL en comandos separados por GO.

        Args:
            script_content: Contenido del script SQL

        Returns:
            Lista de comandos SQL
        """
        commands = []
        current_command = []
        in_multiline_comment = False

        lines = script_content.split('\n')

        for line in lines:
            if '/*' in line:
                in_multiline_comment = True
            if '*/' in line:
                in_multiline_comment = False

            if in_multiline_comment:
                current_command.append(line)
                continue

            stripped = line.strip().upper()
            if stripped == 'GO':
                cmd_text = '\n'.join(current_command).strip()
                if cmd_text:
                    commands.append(cmd_text)
                current_command = []
            else:
                current_command.append(line)

        if current_command:
            cmd_text = '\n'.join(current_command).strip()
            if cmd_text:
                commands.append(cmd_text)

        return commands

    def execute_sql_script(self, script_path: Path) -> bool:
        """
        Ejecuta un script SQL dividiendo por GO.

        Args:
            script_path: Ruta del script SQL

        Returns:
            True si se ejecutó correctamente, False en caso contrario
        """
        if not self.connection:
            raise Exception("No hay conexión a la base de datos")

        try:
            script_content = self.read_sql_file(script_path)
            commands = self.split_sql_script(script_content)

            if not commands:
                logger.warning(f"Script vacío: {script_path.name}")
                return True

            logger.debug(f"Script dividido en {len(commands)} comandos")

            for i, command in enumerate(commands, 1):
                if not command.strip():
                    continue

                try:
                    cursor = self.connection.cursor()
                    cursor.execute(command)
                    self.connection.commit()
                    cursor.close()
                    logger.debug(f"Comando {i}/{len(commands)} ejecutado")
                except Exception as e:
                    logger.error(f"Error en comando {i}/{len(commands)}: {e}")
                    self.connection.rollback()
                    raise

            logger.info(f"✓ Script ejecutado correctamente: {script_path.name}")
            return True

        except Exception as e:
            logger.error(f"✗ Error al ejecutar script {script_path.name}: {e}")
            try:
                self.connection.rollback()
            except Exception:
                pass
            return False
    
    def run(self, dry_run: bool = False):
        """
        Ejecuta todos los scripts SQL en orden de fecha.
        
        Args:
            dry_run: Si es True, solo muestra los scripts que se ejecutarían sin ejecutarlos
        """
        logger.info("=" * 80)
        logger.info("Iniciando ejecución de scripts SQL")
        logger.info("=" * 80)
        
        
        # Encontrar scripts
        scripts = self.find_sql_scripts()
        
        if not scripts:
            logger.warning("No se encontraron scripts SQL con fecha en el nombre")
            return
        
        logger.info(f"Se encontraron {len(scripts)} scripts SQL para ejecutar")
        logger.info("")
        
        if dry_run:
            logger.info("MODO DRY RUN - No se ejecutarán los scripts")
            logger.info("")
        
        # Conectar a la base de datos
        if not dry_run:
            self.connect()
        
        try:
            executed = 0
            failed = 0
            
            for date, script_path in scripts:
                logger.info(f"[{date.strftime('%Y-%m-%d %H:%M')}] {script_path.name}")
                
                if dry_run:
                    logger.info(f"  → Se ejecutaría: {script_path}")
                else:
                    if self.execute_sql_script(script_path):
                        executed += 1
                    else:
                        failed += 1
                        logger.error(f"Deteniendo ejecución debido a error en: {script_path.name}")
                        break
                
                logger.info("")
            
            # Resumen
            logger.info("=" * 80)
            if dry_run:
                logger.info(f"DRY RUN completado: {len(scripts)} scripts listos para ejecutar")
            else:
                logger.info(f"Ejecución completada:")
                logger.info(f"  ✓ Scripts ejecutados exitosamente: {executed}")
                logger.info(f"  ✗ Scripts fallidos: {failed}")
                logger.info("Base de datos utilizada: " + self.connection_string.split(';')[1].split('=')[1])
            logger.info("=" * 80)
            
        finally:
            if not dry_run:
                self.close()


def main():
    """Función principal."""
    # Obtener configuración
    connection_string = config.get_connection_string()
    script_dir = config.get_scripts_directory()
    
    # Verificar si el directorio existe
    if not script_dir.exists():
        logger.error(f"El directorio de scripts no existe: {script_dir}")
        sys.exit(1)
    
    # Verificar si se pasó --dry-run como argumento
    dry_run = '--dry-run' in sys.argv or '-d' in sys.argv
    
    # Crear ejecutor y ejecutar
    runner = SQLScriptRunner(connection_string, script_dir)
    
    try:
        runner.run(dry_run=dry_run)
    except KeyboardInterrupt:
        logger.info("\nEjecución interrumpida por el usuario")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error fatal: {e}")
        import traceback
        logger.error(traceback.format_exc())
        sys.exit(1)


if __name__ == '__main__':
    main()

