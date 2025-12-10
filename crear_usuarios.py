import csv
import subprocess
import sys
import os
import string
import random


def verificar_permisos_root():
    """
    Verifica que el script se esté ejecutando con privilegios de root
    
    Returns:
        bool: True si es root, False en caso contrario
    """
    if os.geteuid() != 0:
        print("✗ ERROR: Este script debe ejecutarse con privilegios de root (sudo)")
        print("  Uso: sudo python3 crear_usuarios.py")
        return False
    return True


def generar_contraseña(longitud=12):
    """
    Genera una contraseña aleatoria segura
    
    Args:
        longitud: Longitud de la contraseña (por defecto 12)
    
    Returns:
        str: Contraseña generada
    """
    # Definir caracteres disponibles
    caracteres = string.ascii_letters + string.digits + string.punctuation
    
    # Generar contraseña aleatoria
    contraseña = ''.join(random.choices(caracteres, k=longitud))
    
    return contraseña


def grupo_existe(nombre_grupo):
    """
    Verifica si un grupo existe en el sistema
    
    Args:
        nombre_grupo: Nombre del grupo a verificar
    
    Returns:
        bool: True si existe, False en caso contrario
    """
    try:
        # Buscar en /etc/group
        with open('/etc/group', 'r') as f:
            for linea in f:
                if linea.startswith(f"{nombre_grupo}:"):
                    return True
        return False
    except Exception as e:
        print(f"  ⚠ Advertencia al verificar grupo: {e}")
        return False


def usuario_existe(nombre_usuario):
    """
    Verifica si un usuario existe en el sistema
    
    Args:
        nombre_usuario: Nombre del usuario a verificar
    
    Returns:
        bool: True si existe, False en caso contrario
    """
    try:
        # Buscar en /etc/passwd
        with open('/etc/passwd', 'r') as f:
            for linea in f:
                if linea.startswith(f"{nombre_usuario}:"):
                    return True
        return False
    except Exception as e:
        print(f"  ⚠ Advertencia al verificar usuario: {e}")
        return False


def crear_grupo(nombre_grupo):
    """
    Crea un grupo en el sistema si no existe
    
    Args:
        nombre_grupo: Nombre del grupo a crear
    
    Returns:
        bool: True si se creó exitosamente o ya existía, False en caso de error
    """
    if grupo_existe(nombre_grupo):
        print(f"  ℹ El grupo '{nombre_grupo}' ya existe")
        return True
    
    try:
        # Ejecutar comando groupadd
        resultado = subprocess.run(
            ['groupadd', nombre_grupo],
            capture_output=True,
            text=True
        )
        
        if resultado.returncode == 0:
            print(f"  ✓ Grupo '{nombre_grupo}' creado exitosamente")
            return True
        else:
            print(f"  ✗ Error al crear grupo '{nombre_grupo}': {resultado.stderr.strip()}")
            return False
    
    except Exception as e:
        print(f"  ✗ Excepción al crear grupo '{nombre_grupo}': {e}")
        return False


def crear_usuario(username, full_name, grupo_principal):
    """
    Crea un usuario en el sistema con su grupo y contraseña
    
    Args:
        username: Nombre de usuario
        full_name: Nombre completo (GECOS)
        grupo_principal: Grupo principal del usuario
    
    Returns:
        str or None: Contraseña generada si se creó exitosamente, None en caso contrario
    """
    # Verificar si el usuario ya existe
    if usuario_existe(username):
        print(f"  ⚠ El usuario '{username}' ya existe. Omitiendo.")
        return None
    
    # Generar contraseña aleatoria
    contraseña = generar_contraseña()
    
    try:
        # Crear usuario con useradd
        # -m: crear directorio home
        # -c: campo GECOS (nombre completo)
        # -g: grupo principal
        # -s: shell por defecto
        comando_useradd = [
            'useradd',
            '-m',                      # Crear directorio home
            '-c', full_name,           # Nombre completo (GECOS)
            '-g', grupo_principal,     # Grupo principal
            '-s', '/bin/bash'          # Shell por defecto
        ]
        
        # Agregar grupos secundarios según el rol
        if grupo_principal == 'developers':
            comando_useradd.extend(['-G', 'sudo'])  # Agregar a sudo
        
        comando_useradd.append(username)
        
        resultado = subprocess.run(
            comando_useradd,
            capture_output=True,
            text=True
        )
        
        if resultado.returncode != 0:
            print(f"  ✗ Error al crear usuario '{username}': {resultado.stderr.strip()}")
            return None
        
        # Establecer contraseña usando chpasswd
        proceso_passwd = subprocess.Popen(
            ['chpasswd'],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Formato: username:password
        stdout, stderr = proceso_passwd.communicate(f"{username}:{contraseña}")
        
        if proceso_passwd.returncode != 0:
            print(f"  ✗ Error al establecer contraseña para '{username}': {stderr.strip()}")
            return None
        
        # Forzar cambio de contraseña en el primer login
        subprocess.run(
            ['chage', '-d', '0', username],
            capture_output=True
        )
        
        print(f"  ✓ Usuario '{username}' creado exitosamente")
        return contraseña
    
    except Exception as e:
        print(f"  ✗ Excepción al crear usuario '{username}': {e}")
        return None


def leer_csv_usuarios(archivo_csv):
    """
    Lee el archivo CSV con la información de usuarios
    
    Args:
        archivo_csv: Ruta del archivo CSV
    
    Returns:
        list: Lista de diccionarios con información de usuarios
    """
    usuarios = []
    
    try:
        with open(archivo_csv, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for linea in reader:
                usuarios.append({
                    'username': linea['username'].strip(),
                    'full_name': linea['full_name'].strip(),
                    'group': linea['group'].strip()
                })
        
        return usuarios
    
    except FileNotFoundError:
        print(f"✗ ERROR: No se encontró el archivo '{archivo_csv}'")
        return None
    except Exception as e:
        print(f"✗ ERROR al leer CSV: {e}")
        return None


def main():
    """Función principal que ejecuta el proceso completo"""
    
    print("=" * 80)
    print("AUTOMATIZACIÓN DE CREACIÓN DE USUARIOS EN LINUX")
    print("=" * 80)
    print()
    
    # Verificar permisos de root
    if not verificar_permisos_root():
        sys.exit(1)
    
    # Configuración
    archivo_csv = "nuevos_usuarios.csv"
    
    # Leer CSV
    print("📋 Paso 1: Leyendo archivo CSV...")
    usuarios = leer_csv_usuarios(archivo_csv)
    
    if usuarios is None:
        sys.exit(1)
    
    print(f"✓ Se encontraron {len(usuarios)} usuarios para procesar\n")
    
    # Obtener lista única de grupos
    grupos_unicos = set(usuario['group'] for usuario in usuarios)
    
    # Crear grupos necesarios
    print(f"👥 Paso 2: Verificando/Creando grupos ({len(grupos_unicos)} grupos)...")
    for grupo in sorted(grupos_unicos):
        crear_grupo(grupo)
    print()
    
    # Crear usuarios
    print(f"👤 Paso 3: Creando usuarios...")
    credenciales = []
    usuarios_creados = 0
    usuarios_omitidos = 0
    
    for usuario in usuarios:
        print(f"\n  Procesando: {usuario['username']} ({usuario['full_name']})")
        
        contraseña = crear_usuario(
            usuario['username'],
            usuario['full_name'],
            usuario['group']
        )
        
        if contraseña:
            credenciales.append({
                'username': usuario['username'],
                'password': contraseña,
                'full_name': usuario['full_name'],
                'group': usuario['group']
            })
            usuarios_creados += 1
        else:
            usuarios_omitidos += 1
    
    print()
    print("=" * 80)
    print("📊 RESUMEN DE EJECUCIÓN")
    print("=" * 80)
    print(f"Usuarios procesados: {len(usuarios)}")
    print(f"Usuarios creados: {usuarios_creados}")
    print(f"Usuarios omitidos: {usuarios_omitidos}")
    print()
    
    # Mostrar credenciales
    if credenciales:
        print("=" * 80)
        print("🔑 CREDENCIALES GENERADAS (CONTRASEÑAS TEMPORALES)")
        print("=" * 80)
        print("⚠ IMPORTANTE: Los usuarios deben cambiar su contraseña en el primer login\n")
        
        print(f"{'Usuario':<15} {'Nombre Completo':<25} {'Grupo':<15} {'Contraseña'}")
        print("-" * 80)
        
        for cred in credenciales:
            print(f"{cred['username']:<15} {cred['full_name']:<25} {cred['group']:<15} {cred['password']}")
        
        print()
        
        # Guardar credenciales en archivo
        archivo_credenciales = "credenciales_usuarios.txt"
        try:
            with open(archivo_credenciales, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("CREDENCIALES DE USUARIOS CREADOS\n")
                f.write("=" * 80 + "\n\n")
                f.write(f"{'Usuario':<15} {'Contraseña':<15} {'Nombre Completo':<25} {'Grupo'}\n")
                f.write("-" * 80 + "\n")
                
                for cred in credenciales:
                    f.write(f"{cred['username']:<15} {cred['password']:<15} {cred['full_name']:<25} {cred['group']}\n")
            
            # Establecer permisos restrictivos (solo root puede leer)
            os.chmod(archivo_credenciales, 0o600)
            print(f"✓ Credenciales guardadas en: {archivo_credenciales}")
            print(f"  (permisos: 600 - solo root puede leer)")
        
        except Exception as e:
            print(f"⚠ No se pudieron guardar las credenciales en archivo: {e}")
    
    print()
    print("=" * 80)
    print("✓ PROCESO COMPLETADO")
    print("=" * 80)


if __name__ == "__main__":
    main()