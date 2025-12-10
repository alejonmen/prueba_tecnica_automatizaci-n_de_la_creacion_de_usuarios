import csv
import random

def generar_csv_usuarios(archivo_salida="nuevos_usuarios.csv", num_usuarios=15):
    """
    Genera un archivo CSV con datos de usuarios ficticios
    
    Args:
        archivo_salida: Nombre del archivo CSV a crear
        num_usuarios: Cantidad de usuarios a generar
    """
    
    # Datos ficticios para generar usuarios
    nombres = [
        "John", "Alice", "Bob", "Charlie", "Diana",
        "Emma", "Frank", "Grace", "Henry", "Isabel",
        "Jack", "Karen", "Louis", "Maria", "Nathan"
    ]
    
    apellidos = [
        "Doe", "Smith", "Jones", "White", "Green",
        "Brown", "Wilson", "Taylor", "Anderson", "Thomas",
        "Jackson", "Martin", "Lee", "Walker", "Harris"
    ]
    
    grupos = ["developers", "marketing", "sales", "operations", "hr"]
    
    # Asegurar que tenemos suficientes combinaciones
    if num_usuarios > len(nombres):
        print(f"⚠ Ajustando a {len(nombres)} usuarios (máximo disponible)")
        num_usuarios = len(nombres)
    
    usuarios = []
    
    for i in range(num_usuarios):
        nombre = nombres[i]
        apellido = apellidos[i]
        
        # Generar username (primera letra nombre + apellido en minúsculas)
        username = (nombre[0] + apellido).lower()
        
        # Nombre completo
        full_name = f"{nombre} {apellido}"
        
        # Asignar grupo (distribución variada)
        if i < 5:
            grupo = "developers"
        elif i < 8:
            grupo = "marketing"
        elif i < 11:
            grupo = "sales"
        elif i < 13:
            grupo = "operations"
        else:
            grupo = "hr"
        
        usuarios.append({
            "username": username,
            "full_name": full_name,
            "group": grupo
        })
    
    # Escribir CSV
    try:
        with open(archivo_salida, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['username', 'full_name', 'group']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            # Escribir cabecera
            writer.writeheader()
            
            # Escribir usuarios
            for usuario in usuarios:
                writer.writerow(usuario)
        
        print(f"✓ Archivo CSV generado: {archivo_salida}")
        print(f"✓ Total de usuarios: {len(usuarios)}")
        print("\n📋 Resumen por grupo:")
        
        # Contar usuarios por grupo
        grupos_count = {}
        for usuario in usuarios:
            grupo = usuario['group']
            grupos_count[grupo] = grupos_count.get(grupo, 0) + 1
        
        for grupo, count in sorted(grupos_count.items()):
            print(f"  • {grupo}: {count} usuarios")
        
        print("\n✓ Vista previa (primeros 5 usuarios):")
        for i, usuario in enumerate(usuarios[:5], 1):
            print(f"  {i}. {usuario['username']:12} | {usuario['full_name']:20} | {usuario['group']}")
        
    except Exception as e:
        print(f"✗ Error al generar CSV: {e}")


if __name__ == "__main__":
    print("=" * 70)
    print("GENERADOR DE CSV DE USUARIOS")
    print("=" * 70)
    print()
    
    generar_csv_usuarios()
    
    print("\n¡Listo! Ahora puedes ejecutar el script de creación de usuarios.")
    print("⚠ IMPORTANTE: El script de creación requiere privilegios de root (sudo)")