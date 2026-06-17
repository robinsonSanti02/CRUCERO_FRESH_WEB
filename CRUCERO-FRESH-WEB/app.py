from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from pathlib import Path

app = Flask(__name__)
app.secret_key = "cambia_esta_clave_en_produccion_crucero_fresh"
DB_PATH = Path(__file__).with_name("crucero_fresh.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            usuario TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            rol TEXT NOT NULL DEFAULT 'Administrador',
            estado TEXT NOT NULL DEFAULT 'Activo'
        );

        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            descripcion TEXT,
            precio REAL NOT NULL,
            imagen TEXT DEFAULT 'img/logo.png',
            estado TEXT NOT NULL DEFAULT 'Activo'
        );

        CREATE TABLE IF NOT EXISTS servicios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            precio REAL NOT NULL,
            estado TEXT NOT NULL DEFAULT 'Activo'
        );

        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT,
            direccion TEXT,
            referencia TEXT,
            estado TEXT NOT NULL DEFAULT 'Activo'
        );
        """
    )

    total_usuarios = cur.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
    if total_usuarios == 0:
        cur.execute(
            "INSERT INTO usuarios(nombre, usuario, password, rol) VALUES (?, ?, ?, ?)",
            ("Administrador", "admin", generate_password_hash("admin123"), "Administrador"),
        )

    total_productos = cur.execute("SELECT COUNT(*) FROM productos").fetchone()[0]
    if total_productos == 0:
        productos = [
            ("Ceviche de Pescado", "Cevichazos", "Pescado fresco marinado en limón peruano, camote y choclo.", 30, "img/ceviche.jpg"),
            ("Ceviche Mixto", "Cevichazos", "Pescado y mariscos con sazón marina de la casa.", 38, "img/mixto.jpg"),
            ("Jalea Mixta", "Calientitos", "Mariscos fritos crocantes con salsa criolla y yucas doradas.", 38, "img/jalea.jpg"),
            ("Arroz con Mariscos", "Arroces", "Arroz jugoso con mariscos frescos y especias.", 30, "img/arroz.jpg"),
            ("Chaufa de Mariscos", "Chaufas", "Chaufa oriental con mariscos y aroma salteado.", 30, "img/chaufa.jpg"),
            ("Ronda Marina Familiar", "Rondas", "Causa acevichada, ceviche, chicharrón mixto, arroz y chaufa.", 60, "img/ronda.jpg"),
        ]
        cur.executemany(
            "INSERT INTO productos(nombre, categoria, descripcion, precio, imagen) VALUES (?, ?, ?, ?, ?)",
            productos,
        )

    total_servicios = cur.execute("SELECT COUNT(*) FROM servicios").fetchone()[0]
    if total_servicios == 0:
        servicios = [
            ("Delivery", "Entrega de pedidos a domicilio según zona.", 5),
            ("Reserva de mesa", "Reserva anticipada para familias o grupos.", 0),
            ("Catering marino", "Atención para reuniones, eventos y cumpleaños.", 120),
        ]
        cur.executemany("INSERT INTO servicios(nombre, descripcion, precio) VALUES (?, ?, ?)", servicios)

    conn.commit()
    conn.close()


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Inicia sesión para entrar al panel.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped_view


@app.before_request
def inicializar():
    init_db()


@app.route("/")
def inicio():
    conn = get_db()
    productos = conn.execute("SELECT * FROM productos WHERE estado='Activo' ORDER BY id DESC").fetchall()
    servicios = conn.execute("SELECT * FROM servicios WHERE estado='Activo' ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", productos=productos, servicios=servicios)


@app.route("/carta")
def carta():
    return render_template("carta.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        password = request.form.get("password", "")
        conn = get_db()
        user = conn.execute("SELECT * FROM usuarios WHERE usuario=? AND estado='Activo'", (usuario,)).fetchone()
        conn.close()
        if user and check_password_hash(user["password"], password):
            session["usuario_id"] = user["id"]
            session["usuario_nombre"] = user["nombre"]
            session["usuario_rol"] = user["rol"]
            return redirect(url_for("dashboard"))
        flash("Usuario o contraseña incorrectos.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("inicio"))


@app.route("/admin")
@login_required
def dashboard():
    conn = get_db()
    stats = {
        "usuarios": conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0],
        "productos": conn.execute("SELECT COUNT(*) FROM productos").fetchone()[0],
        "servicios": conn.execute("SELECT COUNT(*) FROM servicios").fetchone()[0],
        "clientes": conn.execute("SELECT COUNT(*) FROM clientes").fetchone()[0],
    }
    conn.close()
    return render_template("admin/dashboard.html", stats=stats)


# CRUD USUARIOS / LOGIN
@app.route("/admin/usuarios")
@login_required
def usuarios():
    conn = get_db()
    registros = conn.execute("SELECT * FROM usuarios ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("admin/usuarios.html", registros=registros)


@app.route("/admin/usuarios/nuevo", methods=["GET", "POST"])
@login_required
def usuario_nuevo():
    if request.method == "POST":
        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO usuarios(nombre, usuario, password, rol, estado) VALUES (?, ?, ?, ?, ?)",
                (request.form["nombre"], request.form["usuario"], generate_password_hash(request.form["password"]), request.form["rol"], request.form["estado"]),
            )
            conn.commit()
            flash("Usuario creado correctamente.", "ok")
            return redirect(url_for("usuarios"))
        except sqlite3.IntegrityError:
            flash("Ese nombre de usuario ya existe.", "error")
        finally:
            conn.close()
    return render_template("admin/usuario_form.html", registro=None)


@app.route("/admin/usuarios/<int:id>/editar", methods=["GET", "POST"])
@login_required
def usuario_editar(id):
    conn = get_db()
    registro = conn.execute("SELECT * FROM usuarios WHERE id=?", (id,)).fetchone()
    if request.method == "POST":
        password = request.form.get("password", "").strip()
        if password:
            conn.execute("UPDATE usuarios SET nombre=?, usuario=?, password=?, rol=?, estado=? WHERE id=?",
                         (request.form["nombre"], request.form["usuario"], generate_password_hash(password), request.form["rol"], request.form["estado"], id))
        else:
            conn.execute("UPDATE usuarios SET nombre=?, usuario=?, rol=?, estado=? WHERE id=?",
                         (request.form["nombre"], request.form["usuario"], request.form["rol"], request.form["estado"], id))
        conn.commit(); conn.close()
        flash("Usuario actualizado.", "ok")
        return redirect(url_for("usuarios"))
    conn.close()
    return render_template("admin/usuario_form.html", registro=registro)


@app.route("/admin/usuarios/<int:id>/eliminar", methods=["POST"])
@login_required
def usuario_eliminar(id):
    conn = get_db()
    conn.execute("DELETE FROM usuarios WHERE id=? AND id<>?", (id, session["usuario_id"]))
    conn.commit(); conn.close()
    flash("Usuario eliminado. No puedes eliminar tu propia sesión.", "ok")
    return redirect(url_for("usuarios"))


# CRUD PRODUCTOS
@app.route("/admin/productos")
@login_required
def productos():
    conn = get_db(); registros = conn.execute("SELECT * FROM productos ORDER BY id DESC").fetchall(); conn.close()
    return render_template("admin/productos.html", registros=registros)


@app.route("/admin/productos/nuevo", methods=["GET", "POST"])
@app.route("/admin/productos/<int:id>/editar", methods=["GET", "POST"])
@login_required
def producto_form(id=None):
    conn = get_db()
    registro = conn.execute("SELECT * FROM productos WHERE id=?", (id,)).fetchone() if id else None
    if request.method == "POST":
        data = (request.form["nombre"], request.form["categoria"], request.form["descripcion"], float(request.form["precio"]), request.form["imagen"], request.form["estado"])
        if id:
            conn.execute("UPDATE productos SET nombre=?, categoria=?, descripcion=?, precio=?, imagen=?, estado=? WHERE id=?", (*data, id))
            flash("Producto actualizado.", "ok")
        else:
            conn.execute("INSERT INTO productos(nombre, categoria, descripcion, precio, imagen, estado) VALUES (?, ?, ?, ?, ?, ?)", data)
            flash("Producto creado.", "ok")
        conn.commit(); conn.close()
        return redirect(url_for("productos"))
    conn.close()
    return render_template("admin/producto_form.html", registro=registro)


@app.route("/admin/productos/<int:id>/eliminar", methods=["POST"])
@login_required
def producto_eliminar(id):
    conn = get_db(); conn.execute("DELETE FROM productos WHERE id=?", (id,)); conn.commit(); conn.close()
    flash("Producto eliminado.", "ok")
    return redirect(url_for("productos"))


# CRUD SERVICIOS
@app.route("/admin/servicios")
@login_required
def servicios():
    conn = get_db(); registros = conn.execute("SELECT * FROM servicios ORDER BY id DESC").fetchall(); conn.close()
    return render_template("admin/servicios.html", registros=registros)


@app.route("/admin/servicios/nuevo", methods=["GET", "POST"])
@app.route("/admin/servicios/<int:id>/editar", methods=["GET", "POST"])
@login_required
def servicio_form(id=None):
    conn = get_db()
    registro = conn.execute("SELECT * FROM servicios WHERE id=?", (id,)).fetchone() if id else None
    if request.method == "POST":
        data = (request.form["nombre"], request.form["descripcion"], float(request.form["precio"]), request.form["estado"])
        if id:
            conn.execute("UPDATE servicios SET nombre=?, descripcion=?, precio=?, estado=? WHERE id=?", (*data, id)); flash("Servicio actualizado.", "ok")
        else:
            conn.execute("INSERT INTO servicios(nombre, descripcion, precio, estado) VALUES (?, ?, ?, ?)", data); flash("Servicio creado.", "ok")
        conn.commit(); conn.close()
        return redirect(url_for("servicios"))
    conn.close()
    return render_template("admin/servicio_form.html", registro=registro)


@app.route("/admin/servicios/<int:id>/eliminar", methods=["POST"])
@login_required
def servicio_eliminar(id):
    conn = get_db(); conn.execute("DELETE FROM servicios WHERE id=?", (id,)); conn.commit(); conn.close()
    flash("Servicio eliminado.", "ok")
    return redirect(url_for("servicios"))


# CRUD CLIENTES
@app.route("/admin/clientes")
@login_required
def clientes():
    conn = get_db(); registros = conn.execute("SELECT * FROM clientes ORDER BY id DESC").fetchall(); conn.close()
    return render_template("admin/clientes.html", registros=registros)


@app.route("/admin/clientes/nuevo", methods=["GET", "POST"])
@app.route("/admin/clientes/<int:id>/editar", methods=["GET", "POST"])
@login_required
def cliente_form(id=None):
    conn = get_db()
    registro = conn.execute("SELECT * FROM clientes WHERE id=?", (id,)).fetchone() if id else None
    if request.method == "POST":
        data = (request.form["nombre"], request.form["telefono"], request.form["direccion"], request.form["referencia"], request.form["estado"])
        if id:
            conn.execute("UPDATE clientes SET nombre=?, telefono=?, direccion=?, referencia=?, estado=? WHERE id=?", (*data, id)); flash("Cliente actualizado.", "ok")
        else:
            conn.execute("INSERT INTO clientes(nombre, telefono, direccion, referencia, estado) VALUES (?, ?, ?, ?, ?)", data); flash("Cliente creado.", "ok")
        conn.commit(); conn.close()
        return redirect(url_for("clientes"))
    conn.close()
    return render_template("admin/cliente_form.html", registro=registro)


@app.route("/admin/clientes/<int:id>/eliminar", methods=["POST"])
@login_required
def cliente_eliminar(id):
    conn = get_db(); conn.execute("DELETE FROM clientes WHERE id=?", (id,)); conn.commit(); conn.close()
    flash("Cliente eliminado.", "ok")
    return redirect(url_for("clientes"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
