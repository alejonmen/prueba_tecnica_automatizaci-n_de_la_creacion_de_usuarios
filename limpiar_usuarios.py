#!/usr/bin/env python3
"""
Script de Limpieza: Elimina usuarios y grupos de prueba
USAR CON PRECAUCIÓN - Este script elimina usuarios del sistema
"""

import csv
import subprocess
import sys
import os


def verificar_permisos_root():
    """Verifica que el script se ejecute con privilegios de root"""
    if os.geteuid() != 0:
        print("✗ ERROR: Este script debe ejecutarse con privilegios de root (sudo)")
        return False
    return True


def eliminar_usuario(username):
    """
    Elimina un usuario del sistema junto con su directorio home
    
    Args:
        username: Nombre del usuario a eliminar
    
    Returns:
        bool: True si se eliminó exitosamente, False en caso contrario
    """
    try:
        # Verificar si el usuario existe
        resultado_check = subprocess.run(
            ['id', username],
            capture_output=True,
            text=True
        )
        
        if resultado_check.returncode != 0:
            print(f"  ℹ Usuario '{username}' no existe, omitiendo")
            return False
        
        # Eliminar usuario con userdel
        # -r: eliminar también el directorio home y mail spool
        resultado = subprocess.run(
            ['userdel', '-r', username],
            capture_output=True,
            text=True
        )
        
        if resultado.returncode == 0:
            print(f"  ✓ Usuario '{username}' eliminado exitosamente")
            return True
        else:
            print(f"  ✗ Error al eliminar '{username}': {resultado.stderr.strip()}")
            return False
    
    except Exception as e:
        print(f"  ✗ Excepción al eliminar '{username}': {e}")
        return False


def eliminar_grupo(nombre_grupo):
    """
    Elimina un grupo del sistema si no tiene usuarios asociados
    
    Args:
        nombre_grupo: Nombre del grupo a eliminar
    
    Returns:
        bool: True si se eliminó o no existía, False en caso de error
    """
    # Grupos del sistema que no deben eliminarse
    grupos_protegidos = ['root', 'sudo', 'admin', 'users', 'staff']
    
    if nombre_grupo in grupos_protegidos:
        print(f"  ⚠ Grupo '{nombre_grupo}' es un grupo del sistema, no se eliminará")
        return False
    
    try:
        # Verificar si el grupo existe
        resultado_check = subprocess.run(
            ['getent', 'group', nombre_grupo],
            capture_output=True,
            text=True
        )
        
        if resultado_check.returncode != 0:
            print(f"  ℹ Grupo '{nombre_grupo}' no existe, omitiendo")
            return False
        
        # Intentar eliminar grupo
        resultado = subprocess.run(
            ['groupdel', nombre_grupo],
            capture_output=True,
            text=True
        )
        
        if resultado.returncode == 0:
            print(f"  ✓ Grupo '{nombre_grupo}' eliminado exitosamente")
            return True
        else:
            # El grupo puede tener usuarios aún asociados
            print(f"  ⚠ No se pudo eliminar grupo '{nombre_grupo}': {resultado.stderr.strip()}")
            return False
    
    except Exception as e:
        print(f"  ✗ Excepción al eliminar grupo '{nombre_grupo}': {e}")
        return False


def leer_csv_usuarios(archivo_csv):
    """Lee el archivo CSV con usuarios a eliminar"""
    usuarios = []
    
    try:
        with open(archivo_csv, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for linea in reader:
                usuarios.append({
                    'username': linea['username'].strip(),
                    'group': linea['group'].strip()
                })
        
        return usuarios
    
    except FileNotFoundError:
        print(f"✗ ERROR: No se encontró el archivo '{archivo_csv}'")
        return None
    except Exception as e:
        print(f"✗ ERROR al leer CSV: {e}")
        return None


def confirmar_accion():
    """Solicita confirmación del usuario antes de eliminar"""
    print("\n⚠ ADVERTENCIA: Esta acción eliminará usuarios del sistema")
    print("  Los directorios home también serán eliminados")
    respuesta = input("\n¿Está seguro de continuar? (escriba 'SI' para confirmar): ")
    return respuesta.strip().upper() == 'SI'


def main():
    """Función principal"""
    
    print("=" * 80)
    print("SCRIPT DE LIMPIEZA - ELIMINAR USUARIOS DE PRUEBA")
    print("=" * 80)
    print()
    
    # Verificar permisos
    if not verificar_permisos_root():
        sys.exit(1)
    
    archivo_csv = "nuevos_usuarios.csv"
    
    # Leer CSV
    print("📋 Leyendo archivo CSV...")
    usuarios = leer_csv_usuarios(archivo_csv)
    
    if usuarios is None:
        sys.exit(1)
    
    print(f"✓ Se encontraron {len(usuarios)} usuarios para eliminar")
    
    # Mostrar lista de usuarios
    print("\nUsuarios que serán eliminados:")
    for usuario in usuarios:
        print(f"  • {usuario['username']} (grupo: {usuario['group']})")
    
    # Confirmar acción
    if not confirmar_accion():
        print("\n✗ Operación cancelada por el usuario")
        sys.exit(0)
    
    print("\n" + "=" * 80)
    print("🗑️  Eliminando usuarios...")
    print("=" * 80)
    
    # Eliminar usuarios
    usuarios_eliminados = 0
    for usuario in usuarios:
        print(f"\nProcesando: {usuario['username']}")
        if eliminar_usuario(usuario['username']):
            usuarios_eliminados += 1
    
    print("\n" + "=" * 80)
    print("🗑️  Eliminando grupos...")
    print("=" * 80)
    
    # Obtener lista única de grupos
    grupos_unicos = set(usuario['group'] for usuario in usuarios)
    
    # Eliminar grupos
    grupos_eliminados = 0
    for grupo in sorted(grupos_unicos):
        print(f"\nProcesando grupo: {grupo}")
        if eliminar_grupo(grupo):
            grupos_eliminados += 1
    
    # Eliminar archivo de credenciales si existe
    archivo_credenciales = "credenciales_usuarios.txt"
    if os.path.exists(archivo_credenciales):
        try:
            os.remove(archivo_credenciales)
            print(f"\n✓ Archivo de credenciales eliminado: {archivo_credenciales}")
        except Exception as e:
            print(f"\n⚠ No se pudo eliminar {archivo_credenciales}: {e}")
    
    # Resumen
    print("\n" + "=" * 80)
    print("📊 RESUMEN DE LIMPIEZA")
    print("=" * 80)
    print(f"Usuarios eliminados: {usuarios_eliminados}/{len(usuarios)}")
    print(f"Grupos eliminados: {grupos_eliminados}/{len(grupos_unicos)}")
    print("\n✓ LIMPIEZA COMPLETADA")
    print("=" * 80)


if __name__ == "__main__":
    main()