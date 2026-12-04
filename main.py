import database as db
from colorama import Fore, Style, init

init(autoreset=True)

# funciones de validacion


def pedir_texto_obligatorio(mensaje):
    """Pide un texto hasta que el usuario ingrese algo no vacio."""
    while True:
        valor = input(mensaje).strip()
        if valor:
            return valor
        print(Fore.RED + "Error: Este campo es obligatorio.")


def pedir_entero(mensaje, minimo=0):
    """Pide un numero entero valido mayor o igual al minimo."""
    while True:
        try:
            valor = int(input(mensaje).strip())
            if valor >= minimo:
                return valor
            print(Fore.RED + f"Error: el numero debe ser mayor o igual a {minimo}.")
        except ValueError:
            print(Fore.RED + "Error: ingresa un numero entero valido.")


def pedir_flotante(mensaje, minimo=0.0):
    """Pide un numero decimal valido mayor o igual al minimo."""
    while True:
        try:
            entrada = input(mensaje).strip().replace(",", ".")
            valor = float(entrada)
            if valor >= minimo:
                return valor
            print(Fore.RED + f"Error: el valor debe ser mayor o igual a {minimo}.")
        except ValueError:
            print(Fore.RED + "Error: ingresa un numero valido.")


# funciones de visualizacion


def mostrar_tabla(productos):
    """Muestra los productos en columnas alineadas."""
    if not productos:
        print(Fore.YELLOW + "\nNo se encontraron productos para mostrar.")
        return

    print(
        "\n"
        + Fore.CYAN
        + f"{'ID':<5} {'NOMBRE':<22} {'CATEGORIA':<16} {'CANT.':<8} {'PRECIO':<12} {'DESCRIPCIÓN'}"
    )
    print(Fore.CYAN + "-" * 90)

    for prod in productos:
        id_p, nombre, desc, cant, precio, cat = prod
        nombre_c = (nombre[:19] + "...") if len(nombre) > 22 else nombre
        cat_c = (cat[:13] + "...") if cat and len(cat) > 16 else (cat or "Sin cat.")
        desc_c = (desc[:25] + "...") if desc and len(desc) > 28 else (desc or "-")
        print(
            f"{id_p:<5} {nombre_c:<22} {cat_c:<16} {cant:<8} ${precio:<11.2f} {desc_c}"
        )
    print()


# funciones de las opciones del menu


def registrar_producto():
    print(Fore.GREEN + "\n--- REGISTRAR NUEVO PRODUCTO ---")
    nombre = pedir_texto_obligatorio("Nombre del producto: ").title()
    descripcion = input("Descripcion (opcional): ").strip()
    cantidad = pedir_entero("Cantidad disponible: ", minimo=0)
    precio = pedir_flotante("Precio: $", minimo=0.01)
    categoria = input("Categoria (opcional): ").strip().title()

    db.agregar_producto(nombre, descripcion, cantidad, precio, categoria)
    print(Fore.GREEN + f"\nProducto '{nombre}' registrado.")


def visualizar_productos():
    print(Fore.GREEN + "\n--- LISTADO DE PRODUCTOS ---")
    productos = db.obtener_todos()
    mostrar_tabla(productos)


def actualizar_producto():
    print(Fore.GREEN + "\n--- ACTUALIZAR PRODUCTO ---")
    id_prod = pedir_entero("Ingresa el id del producto a modificar: ", minimo=1)
    producto = db.buscar_por_id(id_prod)

    if not producto:
        print(Fore.RED + f"No existe ningun producto con ID {id_prod}.")
        return

    print(
        Fore.YELLOW
        + f"\nEditando: {producto[1]} (Presiona Enter sin escribir nada para mantener el valor actual)"
    )

    nuevo_nombre = input(f"Nombre [{producto[1]}]: ").strip()
    nuevo_nombre = nuevo_nombre.title() if nuevo_nombre else producto[1]

    desc_actual = producto[2] or ""
    nueva_desc_in = input(f"Descripcion [{desc_actual}]: ").strip()
    nueva_desc = nueva_desc_in if nueva_desc_in != "" else desc_actual

    while True:
        cant_in = input(f"Cantidad [{producto[3]}]: ").strip()
        if not cant_in:
            nueva_cant = producto[3]
            break
        try:
            nueva_cant = int(cant_in)
            if nueva_cant >= 0:
                break
            print(Fore.RED + "La cantidad no puede ser negativa.")
        except ValueError:
            print(Fore.RED + "Ingresa un numero entero valido.")

    while True:
        precio_in = input(f"Precio [${producto[4]:.2f}]: ").strip().replace(",", ".")
        if not precio_in:
            nuevo_precio = producto[4]
            break
        try:
            nuevo_precio = float(precio_in)
            if nuevo_precio > 0:
                break
            print(Fore.RED + "El precio debe ser mayor a 0.")
        except ValueError:
            print(Fore.RED + "Ingresa un número válido.")

    cat_actual = producto[5] or ""
    nueva_cat_in = input(f"Categoria [{cat_actual}]: ").strip()
    nueva_cat = nueva_cat_in.title() if nueva_cat_in != "" else cat_actual

    if db.actualizar_producto(
        id_prod, nuevo_nombre, nueva_desc, nueva_cant, nuevo_precio, nueva_cat
    ):
        print(Fore.GREEN + "\nProducto actualizado correctamente.")
    else:
        print(Fore.RED + "\nNo se pudo actualizar el producto.")


def eliminar_producto():
    print(Fore.GREEN + "\n--- ELIMINAR PRODUCTO ---")
    id_prod = pedir_entero("Ingresa el id del producto a eliminar: ", minimo=1)
    producto = db.buscar_por_id(id_prod)

    if not producto:
        print(Fore.RED + f"No existe ningun producto con id {id_prod}.")
        return

    confirmacion = (
        input(
            Fore.YELLOW
            + f"Seguro que queres eliminar '{producto[1]}' (ID {id_prod})? (s/n): "
        )
        .strip()
        .lower()
    )
    if confirmacion == "s":
        db.eliminar_producto(id_prod)
        print(Fore.GREEN + "Producto eliminado correctamente.")
    else:
        print(Fore.CYAN + "Operacion cancelada.")


def buscar_productos():
    print(Fore.GREEN + "\n--- BUSCAR PRODUCTOS ---")
    print("1. Buscar por idd")
    print("2. Buscar por nombre")
    print("3. Buscar por categoría")
    opcion = input("Elegi un criterio de búsqueda: ").strip()

    if opcion == "1":
        id_prod = pedir_entero("Ingresa el id: ", minimo=1)
        prod = db.buscar_por_id(id_prod)
        mostrar_tabla([prod] if prod else [])
    elif opcion == "2":
        nombre = pedir_texto_obligatorio("Ingresa el nombre a buscar: ")
        resultados = db.buscar_por_texto("nombre", nombre)
        mostrar_tabla(resultados)
    elif opcion == "3":
        categoria = pedir_texto_obligatorio("Ingresa la categoria a buscar: ")
        resultados = db.buscar_por_texto("categoria", categoria)
        mostrar_tabla(resultados)
    else:
        print(Fore.RED + "Opcion de busqueda no valida.")


def reporte_stock_bajo():
    print(Fore.GREEN + "\n--- REPORTE DE BAJO STOCK ---")
    limite = pedir_entero("Mostrar productos con cantidad igual o menor a: ", minimo=0)
    productos = db.reporte_bajo_stock(limite)
    mostrar_tabla(productos)


# Menu del programa


def mostrar_menu():
    print(Fore.CYAN + Style.BRIGHT + "\n========================================")
    print(Fore.CYAN + Style.BRIGHT + "      SISTEMA DE GESTIÓN DE INVENTARIO")
    print(Fore.CYAN + Style.BRIGHT + "========================================")
    print("1. Registrar nuevo producto")
    print("2. Visualizar todos los productos")
    print("3. Actualizar producto por ID")
    print("4. Eliminar producto por ID")
    print("5. Buscar producto (ID, Nombre o Categoría)")
    print("6. Reporte de bajo stock")
    print("7. Salir")
    print(Fore.CYAN + "----------------------------------------")


def main():
    db.inicializar_db()

    while True:
        mostrar_menu()
        opcion = input(Fore.WHITE + "Selecciona una opcion (1-7): ").strip()

        if opcion == "1":
            registrar_producto()
        elif opcion == "2":
            visualizar_productos()
        elif opcion == "3":
            actualizar_producto()
        elif opcion == "4":
            eliminar_producto()
        elif opcion == "5":
            buscar_productos()
        elif opcion == "6":
            reporte_stock_bajo()
        elif opcion == "7":
            print(Fore.CYAN + "\nCerrando sistema...")
            break
        else:
            print(Fore.RED + "Opción invalida. Elegi un número del 1 al 7.")


if __name__ == "__main__":
    main()
