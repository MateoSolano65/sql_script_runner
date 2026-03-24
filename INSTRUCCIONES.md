# Instrucciones de Uso Rápido

## Configuración Inicial

1. **Editar la cadena de conexión:**

   Abre el archivo `config.py` y reemplaza:
   - `(user)` → tu usuario de SQL Server
   - `(contraseña)` → tu contraseña de SQL Server

   O crea un archivo `.env` con:
   ```
   SQL_CONNECTION_STRING=Server=sipae-sql-server-dev-saroa.database.windows.net;Database=dev_sipae_restored;User Id=TU_USUARIO;Password=TU_CONTRASEÑA;Encrypt=True;TrustServerCertificate=False;Connection Timeout=30;
   ```

2. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

## Ejecución

### Primera vez (recomendado: modo dry-run)
```bash
python main.py --dry-run
```

Esto mostrará todos los scripts que se ejecutarían sin ejecutarlos realmente.

### Ejecución real
```bash
python main.py
```

## Formato de Fechas en Nombres de Archivos

Los scripts deben tener fecha en el nombre para ser ejecutados:

✅ **Válidos:**
- `20251127_1200_mi_script.sql`
- `20251127_mi_script.sql`
- `20251201_1430_otro_script.sql`

❌ **Ignorados (sin fecha):**
- `mi_script.sql`
- `SIP-122-HU-1.3.8-1_FileDownloadAudit.sql`
- `codigo_unico_final_Productos.sql`

## Logs

Los logs se guardan en `script_execution.log` y también se muestran en consola.

## Notas Importantes

- ⚠️ Los scripts se ejecutan en orden cronológico (más antiguos primero)
- ⚠️ Si un script falla, la ejecución se detiene
- ⚠️ Se hace commit después de cada comando SQL
- ⚠️ Los scripts sin fecha en el nombre son ignorados automáticamente

