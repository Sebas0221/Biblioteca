"""
=============================================================
  SISTEMA DE GESTIÓN DE BIBLIOTECA
  Estructuras de Datos Lineales
=============================================================
  Estructuras utilizadas:
    - Lista enlazada  → catálogo de libros
    - Cola (Queue)    → lista de espera de préstamos
    - Pila (Stack)    → historial de operaciones
    - Arreglo (list)  → registro de usuarios
=============================================================
"""

#  NODO genérico

class Nodo:
    def __init__(self, dato):
        self.dato = dato
        self.siguiente = None


# Catálogo de libros

class ListaEnlazada:
    def __init__(self):
        self.cabeza = None

    def agregar(self, libro):
        nuevo = Nodo(libro)
        if self.cabeza is None:
            self.cabeza = nuevo
        else:
            actual = self.cabeza
            while actual.siguiente:
                actual = actual.siguiente
            actual.siguiente = nuevo

    def buscar_isbn(self, isbn):
        actual = self.cabeza
        while actual:
            if actual.dato["isbn"] == isbn:
                return actual.dato
            actual = actual.siguiente
        return None

    def eliminar(self, isbn):
        if self.cabeza is None:
            return False
        if self.cabeza.dato["isbn"] == isbn:
            self.cabeza = self.cabeza.siguiente
            return True
        actual = self.cabeza
        while actual.siguiente:
            if actual.siguiente.dato["isbn"] == isbn:
                actual.siguiente = actual.siguiente.siguiente
                return True
            actual = actual.siguiente
        return False

    def listar(self):
        libros = []
        actual = self.cabeza
        while actual:
            libros.append(actual.dato)
            actual = actual.siguiente
        return libros


# Lista de espera

class Cola:
    def __init__(self):
        self.frente = None
        self.final = None

    def encolar(self, dato):
        nuevo = Nodo(dato)
        if self.final:
            self.final.siguiente = nuevo
        self.final = nuevo
        if self.frente is None:
            self.frente = nuevo

    def desencolar(self):
        if self.frente is None:
            return None
        dato = self.frente.dato
        self.frente = self.frente.siguiente
        if self.frente is None:
            self.final = None
        return dato

    def esta_vacia(self):
        return self.frente is None

    def listar(self):
        elementos = []
        actual = self.frente
        while actual:
            elementos.append(actual.dato)
            actual = actual.siguiente
        return elementos

# Historial de operaciones

class Pila:
    def __init__(self):
        self.tope = None

    def apilar(self, dato):
        nuevo = Nodo(dato)
        nuevo.siguiente = self.tope
        self.tope = nuevo

    def desapilar(self):
        if self.tope is None:
            return None
        dato = self.tope.dato
        self.tope = self.tope.siguiente
        return dato

    def esta_vacia(self):
        return self.tope is None

    def listar(self):
        elementos = []
        actual = self.tope
        while actual:
            elementos.append(actual.dato)
            actual = actual.siguiente
        return elementos

# Registro de usuarios

class RegistroUsuarios:
    def __init__(self):
        self.usuarios = []   

    def agregar(self, usuario):
        if any(u["id"] == usuario["id"] for u in self.usuarios):
            return False
        self.usuarios.append(usuario)
        return True

    def buscar(self, id_usuario):
        for u in self.usuarios:
            if u["id"] == id_usuario:
                return u
        return None

    def eliminar(self, id_usuario):
        for i, u in enumerate(self.usuarios):
            if u["id"] == id_usuario:
                del self.usuarios[i]
                return True
        return False

    def listar(self):
        return list(self.usuarios)

#  SISTEMA CENTRAL

class SistemaBiblioteca:
    def __init__(self):
        self.catalogo      = ListaEnlazada()
        self.usuarios_reg  = RegistroUsuarios()
        self.lista_espera  = {}          
        self.historial     = Pila()
        self.prestamos_act = {}          

    # Libros 
    def agregar_libro(self, isbn, titulo, autor, anio):
        if self.catalogo.buscar_isbn(isbn):
            print(f"  ERROR: El libro '{titulo}' ya existe en el catálogo.")
            return
        libro = {"isbn": isbn, "titulo": titulo, "autor": autor,
                 "anio": anio, "disponible": True}
        self.catalogo.agregar(libro)
        self.historial.apilar({"op": "AGREGAR_LIBRO", "datos": libro})
        print(f"  OK: Libro '{titulo}' agregado al catálogo.")

    def eliminar_libro(self, isbn):
        libro = self.catalogo.buscar_isbn(isbn)
        if not libro:
            print("  ERROR: Libro no encontrado.")
            return
        if not libro["disponible"]:
            print("  ERROR: No se puede eliminar, el libro está prestado.")
            return
        self.catalogo.eliminar(isbn)
        self.historial.apilar({"op": "ELIMINAR_LIBRO", "datos": libro})
        print(f"  OK: Libro '{libro['titulo']}' eliminado.")

    def listar_libros(self):
        libros = self.catalogo.listar()
        if not libros:
            print("  El catálogo está vacío.")
            return
        print(f"\n  {'ISBN':<20} {'Título':<35} {'Autor':<25} {'Año':<6} {'Estado'}")
        print("  " + "-" * 95)
        for l in libros:
            estado = "Disponible" if l["disponible"] else "Prestado"
            print(f"  {l['isbn']:<20} {l['titulo']:<35} {l['autor']:<25} {l['anio']:<6} {estado}")

    def buscar_libro(self, isbn):
        libro = self.catalogo.buscar_isbn(isbn)
        if not libro:
            print("  Libro no encontrado.")
            return
        estado = "Disponible" if libro["disponible"] else "Prestado"
        print(f"  ISBN   : {libro['isbn']}")
        print(f"  Título : {libro['titulo']}")
        print(f"  Autor  : {libro['autor']} ({libro['anio']})")
        print(f"  Estado : {estado}")

    # Usuarios 
    def agregar_usuario(self, id_usuario, nombre, email):
        usuario = {"id": id_usuario, "nombre": nombre,
                   "email": email, "prestamos": []}
        if self.usuarios_reg.agregar(usuario):
            self.historial.apilar({"op": "AGREGAR_USUARIO", "datos": usuario})
            print(f"  OK: Usuario '{nombre}' registrado.")
        else:
            print(f"  ERROR: El ID '{id_usuario}' ya existe.")

    def eliminar_usuario(self, id_usuario):
        usuario = self.usuarios_reg.buscar(id_usuario)
        if not usuario:
            print("  ERROR: Usuario no encontrado.")
            return
        if usuario["prestamos"]:
            print("  ERROR: El usuario tiene préstamos activos.")
            return
        self.usuarios_reg.eliminar(id_usuario)
        self.historial.apilar({"op": "ELIMINAR_USUARIO", "datos": usuario})
        print(f"  OK: Usuario '{usuario['nombre']}' eliminado.")

    def listar_usuarios(self):
        usuarios = self.usuarios_reg.listar()
        if not usuarios:
            print("  No hay usuarios registrados.")
            return
        print(f"\n  {'ID':<8} {'Nombre':<25} {'Email':<30} {'Préstamos activos'}")
        print("  " + "-" * 75)
        for u in usuarios:
            print(f"  {u['id']:<8} {u['nombre']:<25} {u['email']:<30} {len(u['prestamos'])}")

    # Préstamos 
    def prestar_libro(self, isbn, id_usuario):
        libro   = self.catalogo.buscar_isbn(isbn)
        usuario = self.usuarios_reg.buscar(id_usuario)
        if not libro:
            print("  ERROR: Libro no encontrado.")
            return
        if not usuario:
            print("  ERROR: Usuario no encontrado.")
            return
        if not libro["disponible"]:
            if isbn not in self.lista_espera:
                self.lista_espera[isbn] = Cola()
            self.lista_espera[isbn].encolar(id_usuario)
            pos = len(self.lista_espera[isbn].listar())
            print(f"  INFO: Libro no disponible. '{usuario['nombre']}' añadido a lista de espera (posición {pos}).")
            return
        libro["disponible"] = False
        usuario["prestamos"].append(isbn)
        self.prestamos_act[isbn] = id_usuario
        self.historial.apilar({"op": "PRESTAMO", "datos": {"isbn": isbn, "usuario": id_usuario}})
        print(f"  OK: Préstamo realizado — '{libro['titulo']}' → {usuario['nombre']}.")

    def devolver_libro(self, isbn, id_usuario):
        libro   = self.catalogo.buscar_isbn(isbn)
        usuario = self.usuarios_reg.buscar(id_usuario)
        if not libro:
            print("  ERROR: Libro no encontrado.")
            return
        if not usuario or isbn not in usuario["prestamos"]:
            print("  ERROR: Este usuario no tiene ese libro prestado.")
            return
        libro["disponible"] = True
        usuario["prestamos"].remove(isbn)
        del self.prestamos_act[isbn]
        self.historial.apilar({"op": "DEVOLUCION", "datos": {"isbn": isbn, "usuario": id_usuario}})
        print(f"  OK: Devolución registrada — '{libro['titulo']}'.")

        if isbn in self.lista_espera and not self.lista_espera[isbn].esta_vacia():
            siguiente = self.lista_espera[isbn].desencolar()
            print(f"  INFO: Asignando libro al siguiente en lista de espera ({siguiente})...")
            self.prestar_libro(isbn, siguiente)

    def listar_prestamos(self):
        if not self.prestamos_act:
            print("  No hay préstamos activos.")
            return
        print(f"\n  {'ISBN':<20} {'Título':<35} {'Usuario ID'}")
        print("  " + "-" * 65)
        for isbn, uid in self.prestamos_act.items():
            libro = self.catalogo.buscar_isbn(isbn)
            print(f"  {isbn:<20} {libro['titulo']:<35} {uid}")

    # Historial 
    def ver_historial(self):
        ops = self.historial.listar()
        if not ops:
            print("  Historial vacío.")
            return
        print(f"\n  {'#':<4} {'Operación':<20} {'Datos'}")
        print("  " + "-" * 70)
        for i, op in enumerate(ops, 1):
            print(f"  {i:<4} {op['op']:<20} {op['datos']}")

    def deshacer(self):
        op = self.historial.desapilar()
        if not op:
            print("  No hay operaciones para deshacer.")
            return
        print(f"  OK: Operación '{op['op']}' deshecha. Datos: {op['datos']}")

# prueba de todas las funcionalidades

def separador(titulo=""):
    print("\n" + "=" * 55)
    if titulo:
        print(f"  {titulo}")
        print("=" * 55)

if __name__ == "__main__":

    s = SistemaBiblioteca()

    # 1. Agregar libros
    separador("1. AGREGAR LIBROS — Lista Enlazada")
    s.agregar_libro("978-0-061-96436-9", "El Alquimista",               "Paulo Coelho",        1988)
    s.agregar_libro("978-0-743-27356-5", "El Gran Gatsby",              "F. Scott Fitzgerald", 1925)
    s.agregar_libro("978-0-452-28423-4", "1984",                        "George Orwell",       1949)
    s.agregar_libro("978-0-316-76948-0", "El Guardián entre el Centeno","J.D. Salinger",       1951)
    s.agregar_libro("978-0-452-28423-4", "1984",                        "George Orwell",       1949)  

    separador("Catálogo completo")
    s.listar_libros()

    separador("Buscar libro por ISBN")
    s.buscar_libro("978-0-452-28423-4")

    # 2. Agregar usuarios
    separador("2. REGISTRAR USUARIOS — Arreglo")
    s.agregar_usuario("U001", "Ana García",    "ana@email.com")
    s.agregar_usuario("U002", "Luis Martínez", "luis@email.com")
    s.agregar_usuario("U003", "María López",   "maria@email.com")
    s.agregar_usuario("U001", "Repetido",      "x@x.com")  

    separador("Lista de usuarios")
    s.listar_usuarios()

    # 3. Préstamos
    separador("3. PRÉSTAMOS Y COLA DE ESPERA — Cola FIFO")
    s.prestar_libro("978-0-452-28423-4", "U001")  
    s.prestar_libro("978-0-452-28423-4", "U002")   
    s.prestar_libro("978-0-452-28423-4", "U003")   
    s.prestar_libro("978-0-061-96436-9", "U002")   

    separador("Préstamos activos")
    s.listar_prestamos()

    # 4. Devolución + asignación automática
    separador("4. DEVOLUCIÓN — asignación automática desde Cola")
    s.devolver_libro("978-0-452-28423-4", "U001")

    separador("Préstamos activos tras devolución")
    s.listar_prestamos()

    # 5. Eliminar libro prestado
    separador("5. ELIMINAR LIBRO PRESTADO — debe fallar")
    s.eliminar_libro("978-0-452-28423-4")

    # 6. Eliminar usuario con préstamo
    separador("6. ELIMINAR USUARIO CON PRÉSTAMO — debe fallar")
    s.eliminar_usuario("U002")

    # 7. Historial
    separador("7. HISTORIAL DE OPERACIONES — Pila LIFO")
    s.ver_historial()

    # 8. Deshacer
    separador("8. DESHACER ÚLTIMA OPERACIÓN — Pila LIFO")
    s.deshacer()
    s.deshacer()

    separador("Catálogo final")
    s.listar_libros()
