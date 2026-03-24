# Ejecutor de Scripts SQL

Este proyecto ejecuta scripts SQL en orden cronológico basado en la fecha incluida en el nombre del archivo.

## Requisitos

- Python 3.12 o superior (compatible con Python 3.14.2)
- Acceso a SQL Server Azure
- Driver ODBC para SQL Server instalado

### Instalación del Driver ODBC

**Windows:**
- Descargar e instalar [ODBC Driver for SQL Server](https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)

**Linux:**
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y unixodbc-dev unixodbc
curl https://packages.microsoft.com/keys/microsoft.asc | sudo apt-key add -
curl https://packages.microsoft.com/config/ubuntu/$(lsb_release -rs)/prod.list | sudo tee /etc/apt/sources.list.d/mssql-release.list
sudo apt-get update
sudo ACCEPT_EULA=Y apt-get install -y msodbcsql18
```

## Instalación

1. Instalar dependencias:
```bash
pip install -r requirements.txt
```
O

```bash
python -m pip install -r requirements.txt
```

2. Configurar la cadena de conexión:

**Opción 1: Usar archivo .env (recomendado)**
```bash
# Crear archivo .env en este directorio
# Agregar la siguiente línea (reemplazar user y contraseña):
SQL_CONNECTION_STRING=Server=sipae-sql-server-dev-saroa.database.windows.net;Database=dev_sipae_restored;User Id=tu_usuario;Password=tu_contraseña;Encrypt=True;TrustServerCertificate=False;Connection Timeout=30;
```

**Opción 2: Editar config.py directamente**
Editar el archivo `config.py` y reemplazar `(user)` y `(contraseña)` en `DEFAULT_CONNECTION_STRING` con tus credenciales reales.

## Uso

### Ejecución Normal

Ejecuta todos los scripts SQL en orden de fecha:

```bash
python main.py
```

### Modo Dry Run

Ver qué scripts se ejecutarían sin ejecutarlos realmente:

```bash
python main.py --dry-run
# o
python main.py -d
```

## Formato de Nombres de Archivos

Los scripts SQL deben tener una fecha en el nombre del archivo para ser ejecutados. Formatos soportados:

- `YYYYMMDD_HHMM_nombre.sql` - Ejemplo: `20251127_1200_mi_script.sql`
- `YYYYMMDD_nombre.sql` - Ejemplo: `20251127_mi_script.sql`

Los scripts sin fecha en el nombre serán ignorados.

## Estructura de Directorios

El proyecto busca scripts SQL recursivamente en la carpeta `../scripts` (relativo al directorio del proyecto).

```
apis_microservicios/
├── scripts/              # Scripts SQL a ejecutar
│   ├── 20251125_2307_script1.sql
│   ├── 20251127_1200_script2.sql
│   └── subdirectorio/
│       └── 20251201_script3.sql
└── sql_script_runner/    # Este proyecto
    ├── main.py
    ├── requirements.txt
    ├── .env
    └── README.md
```

## Logs

Los logs se guardan en `script_execution.log` y también se muestran en la consola.

## Manejo de Errores

- Si un script falla, la ejecución se detiene
- Se realiza rollback automático en caso de error
- Los errores se registran en el log con detalles

## Notas

- Los scripts se ejecutan en transacciones
- Los comandos separados por `GO` se ejecutan secuencialmente
- Se respeta el orden cronológico basado en la fecha del nombre del archivo

