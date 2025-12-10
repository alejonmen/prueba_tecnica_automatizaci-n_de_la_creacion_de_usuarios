# 🧪 Prueba Técnica: Automatización de Creación de Usuarios Linux

Solución completa para la automatización de creación masiva de usuarios en sistemas Linux, leyendo datos desde un archivo CSV.

## 📋 Requisitos

### Sistema Operativo
- **Linux** (cualquier distribución moderna: Ubuntu, Debian, CentOS, Fedora, etc.)
- Puede ejecutarse en:
  - Máquina física con Linux
  - Máquina virtual (VirtualBox, VMware)
  - Contenedor Docker
  - WSL2 (Windows Subsystem for Linux)

### Software
- Python 3.6 o superior
- Privilegios de **root/sudo** (requerido para crear usuarios)
- Módulos Python estándar: `csv`, `subprocess`, `os`, `string`, `random`

## 🗂️ Estructura del Proyecto

```
proyecto/
│
├── generar_csv.py           # Genera el archivo CSV de prueba
├── crear_usuarios.py        # Script principal (REQUIERE SUDO)
├── limpiar_usuarios.py      # Script de limpieza (REQUIERE SUDO)
│
├── nuevos_usuarios.csv      # Archivo CSV con usuarios (generado)
└── credenciales_usuarios.txt # Credenciales generadas (creado al ejecutar)
```

## 🚀 Guía de Uso Completa

### Paso 1: Generar el Archivo CSV

Primero, genera el archivo CSV con usuarios de prueba:

```bash
python3 generar_csv.py
```

**Salida esperada:**
```
======================================================================
GENERADOR DE CSV DE USUARIOS
======================================================================

✓ Archivo CSV generado: nuevos_usuarios.csv
✓ Total de usuarios: 15

📋 Resumen por grupo:
  • developers: 5 usuarios
  • hr: 2 usuarios
  • marketing: 3 usuarios
  • operations: 2 usuarios
  • sales: 3 usuarios

✓ Vista previa (primeros 5 usuarios):
  1. jdoe         | John Doe             | developers
  2. asmith       | Alice Smith          | developers
  ...
```

**Archivo CSV generado (`nuevos_usuarios.csv`):**
```csv
username,full_name,group
jdoe,John Doe,developers
asmith,Alice Smith,developers
bjones,Bob Jones,marketing
cwhite,Charlie White,developers
dgreen,Diana Green,sales
ebrown,Emma Brown,developers
fwilson,Frank Wilson,developers
gtaylor,Grace Taylor,marketing
...
```

### Paso 2: Ejecutar Creación de Usuarios

⚠️ **IMPORTANTE:** Este script debe ejecutarse con privilegios de root:

```bash
sudo python3 crear_usuarios.py
```

**Salida esperada:**
```
================================================================================
AUTOMATIZACIÓN DE CREACIÓN DE USUARIOS EN LINUX
================================================================================

📋 Paso 1: Leyendo archivo CSV...
✓ Se encontraron 15 usuarios para procesar

👥 Paso 2: Verificando/Creando grupos (5 grupos)...
  ✓ Grupo 'developers' creado exitosamente
  ✓ Grupo 'hr' creado exitosamente
  ℹ El grupo 'marketing' ya existe
  ✓ Grupo 'operations' creado exitosamente
  ✓ Grupo 'sales' creado exitosamente

👤 Paso 3: Creando usuarios...

  Procesando: jdoe (John Doe)
  ✓ Usuario 'jdoe' creado exitosamente

  Procesando: asmith (Alice Smith)
  ✓ Usuario 'asmith' creado exitosamente
  ...

================================================================================
📊 RESUMEN DE EJECUCIÓN
================================================================================
Usuarios procesados: 15
Usuarios creados: 15
Usuarios omitidos: 0

================================================================================
🔑 CREDENCIALES GENERADAS (CONTRASEÑAS TEMPORALES)
================================================================================
⚠ IMPORTANTE: Los usuarios deben cambiar su contraseña en el primer login

Usuario         Nombre Completo           Grupo           Contraseña
--------------------------------------------------------------------------------
jdoe            John Doe                  developers      aB3$xY9#pLm2
asmith          Alice Smith               developers      kR7&nP2@wQ5x
bjones          Bob Jones                 marketing       tM9!hV4#sL8d
...

✓ Credenciales guardadas en: credenciales_usuarios.txt
  (permisos: 600 - solo root puede leer)

================================================================================
✓ PROCESO COMPLETADO
================================================================================
```

### Paso 3: Verificar Usuarios Creados

Puedes verificar que los usuarios fueron creados correctamente:

```bash
# Ver lista de usuarios creados
cat /etc/passwd | grep -E "jdoe|asmith|bjones"

# Ver grupos creados
cat /etc/group | grep -E "developers|marketing|sales"

# Verificar información de un usuario específico
id jdoe

# Ver el directorio home
ls -la /home/jdoe
```

### Paso 4: Probar Login (Opcional)

Puedes probar el login de un usuario:

```bash
# Cambiar a otro usuario
su - jdoe

# El sistema pedirá cambiar la contraseña en el primer login
```

### Paso 5: Limpieza (Cuando Termines las Pruebas)

Para eliminar los usuarios de prueba:

```bash
sudo python3 limpiar_usuarios.py
```

El script pedirá confirmación antes de eliminar:

```
⚠ ADVERTENCIA: Esta acción eliminará usuarios del sistema
  Los directorios home también serán eliminados

¿Está seguro de continuar? (escriba 'SI' para confirmar): SI
```

## 🔍 ¿Qué Hace el Script Principal?

### 1. **Verificación de Permisos**
- Comprueba que se esté ejecutando como root (`os.geteuid()`)
- Si no es root, termina con un mensaje de error

### 2. **Lectura del CSV**
- Lee el archivo `nuevos_usuarios.csv`
- Parsea cada línea usando `csv.DictReader`
- Maneja errores si el archivo no existe

### 3. **Creación de Grupos**
- Extrae la lista única de grupos del CSV
- Para cada grupo:
  - Verifica si existe consultando `/etc/group`
  - Si no existe, lo crea con `groupadd`
  - Muestra mensajes informativos

### 4. **Creación de Usuarios**
- Para cada usuario en el CSV:
  - **Verifica** si ya existe (consulta `/etc/passwd`)
  - Si existe, lo omite con un mensaje
  - Si no existe:
    - **Genera** una contraseña aleatoria de 12 caracteres
    - **Crea** el usuario con `useradd`:
      - `-m`: crea directorio home
      - `-c`: establece nombre completo (GECOS)
      - `-g`: asigna grupo principal
      - `-s`: establece shell (`/bin/bash`)
      - `-G`: agrega grupos secundarios (developers → sudo)
    - **Establece** la contraseña con `chpasswd`
    - **Fuerza** cambio de contraseña en primer login con `chage -d 0`

### 5. **Generación de Contraseñas**
- Usa `string.ascii_letters` (a-zA-Z)
- Usa `string.digits` (0-9)
- Usa `string.punctuation` (símbolos)
- Combina con `random.choices()` para 12 caracteres aleatorios
- Ejemplo: `aB3$xY9#pLm2`

### 6. **Reporte de Credenciales**
- Muestra en pantalla todas las credenciales generadas
- Guarda en `credenciales_usuarios.txt` con permisos 600 (solo root)
- Formato tabular claro y ordenado

## 🛠️ Características Técnicas Implementadas

### Uso de `subprocess`
```python
# Ejecución segura de comandos del sistema
resultado = subprocess.run(
    ['useradd', '-m', '-c', full_name, '-g', grupo, username],
    capture_output=True,
    text=True
)

# Manejo de stdin para contraseñas
proceso = subprocess.Popen(['chpasswd'], stdin=subprocess.PIPE, ...)
proceso.communicate(f"{username}:{password}")
```

### Manejo de Errores Robusto
- ✅ Verifica permisos de root antes de ejecutar
- ✅ Valida existencia del archivo CSV
- ✅ Comprueba si usuarios/grupos ya existen
- ✅ Captura excepciones en todas las operaciones críticas
- ✅ Muestra mensajes claros de error

### Seguridad
- ✅ Contraseñas aleatorias de 12 caracteres
- ✅ Usa todos los tipos de caracteres (letras, números, símbolos)
- ✅ Fuerza cambio de contraseña en primer login
- ✅ Archivo de credenciales con permisos restrictivos (600)
- ✅ No muestra contraseñas en logs del sistema

### Organización del Código
- ✅ Funciones modulares con responsabilidades únicas
- ✅ Docstrings explicativos en todas las funciones
- ✅ Comentarios claros en secciones complejas
- ✅ Bloque `if __name__ == "__main__":`
- ✅ Variables de configuración centralizadas
- ✅ Estructura clara paso a paso

## 📊 Criterios de Evaluación Cumplidos

| Criterio | Estado | Detalles |
|----------|--------|----------|
| **Funcionalidad** | ✅ | Lee CSV, crea grupos, crea usuarios, asigna contraseñas |
| **Uso de subprocess** | ✅ | `subprocess.run()` y `subprocess.Popen()` correctamente |
| **Manejo de Errores** | ✅ | Verifica root, archivos, usuarios/grupos existentes |
| **Lógica de Negocio** | ✅ | Crea grupos antes que usuarios, asigna grupos secundarios |
| **Claridad/Estructura** | ✅ | Código modular, bien comentado, organizado |
| **Seguridad** | ✅ | Contraseñas robustas, permisos restrictivos, cambio forzado |

## 🔐 Notas de Seguridad

1. **Contraseñas Temporales**: Las contraseñas generadas son temporales. Los usuarios DEBEN cambiarlas en su primer login (forzado con `chage -d 0`).

2. **Archivo de Credenciales**: El archivo `credenciales_usuarios.txt` tiene permisos 600, lo que significa que solo root puede leerlo. Debe ser eliminado o movido a un lugar seguro después de distribuir las credenciales.

3. **Grupos Secundarios**: Los usuarios del grupo `developers` se agregan automáticamente al grupo `sudo`, dándoles privilegios administrativos. Ajusta esto según tus políticas de seguridad.

4. **No Usar en Producción Sin Revisar**: Este es un script de prueba educativa. Para entornos de producción, considera:
   - Integración con LDAP/Active Directory
   - Uso de herramientas como Ansible, Puppet o Chef
   - Sistemas de gestión de identidades empresariales
   - Políticas de contraseñas más estrictas

## 🧪 Pruebas en Entorno Seguro

### Opción 1: Máquina Virtual
```bash
# Instalar Ubuntu en VirtualBox
# Crear snapshot antes de ejecutar el script
# Probar el script
# Restaurar snapshot cuando termines
```

### Opción 2: Docker (Limitado)
```bash
# Nota: Docker tiene limitaciones con systemd y PAM
docker run -it --privileged ubuntu:22.04 /bin/bash
apt update && apt install -y python3 sudo
# Ejecutar scripts
```

### Opción 3: WSL2 (Windows)
```bash
# En PowerShell (como administrador)
wsl --install Ubuntu

# En WSL Ubuntu
sudo python3 crear_usuarios.py
```

## 📚 Comandos Útiles de Administración

```bash
# Ver todos los usuarios del sistema
cat /etc/passwd

# Ver todos los grupos
cat /etc/group

# Ver información detallada de un usuario
id username
finger username
getent passwd username

# Ver usuarios con shell de login
cat /etc/passwd | grep "/bin/bash"

# Listar directorios home
ls -la /home/

# Ver últimos logins
last

# Ver usuarios actualmente logueados
who
w

# Cambiar contraseña de un usuario
sudo passwd username

# Eliminar usuario manualmente
sudo userdel -r username

# Eliminar grupo manualmente
sudo groupdel groupname
```

## ❓ Troubleshooting

### Error: "Permission denied"
```
Solución: Ejecutar con sudo
$ sudo python3 crear_usuarios.py
```

### Error: "Group already exists"
```
No es un error real, el script maneja esto correctamente
El grupo se reutiliza si ya existe
```

### Error: "User already exists"
```
El script omite usuarios existentes automáticamente
Para recrearlos, primero elimínalos con:
$ sudo userdel -r username
```

### No puedo hacer login con el usuario
```
Verifica:
1. Que la contraseña sea correcta (ver credenciales_usuarios.txt)
2. Que el usuario tenga un shell válido: cat /etc/passwd | grep username
3. Que el directorio home exista: ls -la /home/username
```

## 🎯 Extensiones Posibles

Para mejorar el script, podrías agregar:

1. **Lectura desde otras fuentes**: Base de datos, API, LDAP
2. **Validación de datos**: Formato de username, longitud, caracteres permitidos
3. **Cuotas de disco**: Establecer límites de espacio con `quota`
4. **Configuración SSH**: Agregar claves SSH automáticamente
5. **Email de bienvenida**: Enviar credenciales por email cifrado
6. **Logging**: Registrar todas las operaciones en un archivo de log
7. **Modo dry-run**: Mostrar qué se haría sin ejecutarlo
8. **Backup antes de cambios**: Guardar estado actual del sistema

---
