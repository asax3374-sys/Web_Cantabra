from flask import Flask, render_template, request, redirect, url_for, flash, Response
from db import get_connection
import csv
import io
from datetime import date, datetime

app = Flask(__name__)
app.secret_key = "cantabra_secret_2024"

# ─────────────────────────────────────────────
#  DASHBOARD
# ─────────────────────────────────────────────
@app.route("/")
def dashboard():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)

    cur.execute("SELECT COUNT(*) AS total FROM pedidos")
    total_pedidos = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS total FROM pedidos WHERE estado = 'pendiente'")
    pedidos_pendientes = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS total FROM pedidos WHERE estado = 'procesando'")
    pedidos_procesando = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS total FROM pedidos WHERE estado = 'enviado'")
    pedidos_enviados = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS total FROM pedidos WHERE estado = 'entregado'")
    pedidos_entregados = cur.fetchone()["total"]

    cur.execute("SELECT COALESCE(SUM(total),0) AS total FROM pedidos WHERE estado='entregado'")
    ingresos = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS total FROM productos WHERE stock <= stock_minimo")
    bajo_stock = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS total FROM productos")
    total_productos = cur.fetchone()["total"]

    cur.execute("""
        SELECT p.numero_pedido, c.nombre AS cliente, p.fecha_pedido, p.total, p.estado
        FROM pedidos p
        LEFT JOIN clientes c ON p.cliente_id = c.id
        ORDER BY p.fecha_pedido DESC LIMIT 5
    """)
    ultimos_pedidos = cur.fetchall()

    cur.execute("""
        SELECT nombre, stock, stock_minimo
        FROM productos WHERE stock <= stock_minimo
        ORDER BY stock ASC LIMIT 5
    """)
    productos_bajo_stock = cur.fetchall()

    conn.close()
    return render_template("dashboard.html",
        total_pedidos=total_pedidos,
        pedidos_pendientes=pedidos_pendientes,
        pedidos_procesando=pedidos_procesando,
        pedidos_enviados=pedidos_enviados,
        pedidos_entregados=pedidos_entregados,
        ingresos=ingresos,
        bajo_stock=bajo_stock,
        total_productos=total_productos,
        ultimos_pedidos=ultimos_pedidos,
        productos_bajo_stock=productos_bajo_stock
    )

# ─────────────────────────────────────────────
#  PRODUCTOS
# ─────────────────────────────────────────────
@app.route("/productos")
def productos():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT p.*, pr.nombre AS proveedor_nombre
        FROM productos p
        LEFT JOIN proveedores pr ON p.proveedor_id = pr.id
        ORDER BY p.fecha_ingreso DESC
    """)
    productos = cur.fetchall()
    conn.close()
    return render_template("productos.html", productos=productos)

@app.route("/productos/nuevo")
def nuevo_producto():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, nombre FROM proveedores ORDER BY nombre")
    proveedores = cur.fetchall()
    conn.close()
    return render_template("nuevo_producto.html", proveedores=proveedores)

@app.route("/productos/guardar", methods=["POST"])
def guardar_producto():
    data = request.form
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO productos (codigo, nombre, descripcion, categoria, proveedor_id,
                precio_compra, precio_venta, stock, stock_minimo, fecha_ingreso)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            data["codigo"], data["nombre"], data["descripcion"],
            data["categoria"], data["proveedor_id"] or None,
            data["precio_compra"], data["precio_venta"],
            data["stock"], data["stock_minimo"], data["fecha_ingreso"]
        ))
        conn.commit()
        flash("Producto registrado correctamente.", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error al guardar: {e}", "error")
    conn.close()
    return redirect(url_for("productos"))

@app.route("/productos/editar/<int:id>")
def editar_producto(id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM productos WHERE id = %s", (id,))
    producto = cur.fetchone()
    cur.execute("SELECT id, nombre FROM proveedores ORDER BY nombre")
    proveedores = cur.fetchall()
    conn.close()
    return render_template("editar_producto.html", producto=producto, proveedores=proveedores)

@app.route("/productos/actualizar/<int:id>", methods=["POST"])
def actualizar_producto(id):
    data = request.form
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            UPDATE productos SET codigo=%s, nombre=%s, descripcion=%s, categoria=%s,
            proveedor_id=%s, precio_compra=%s, precio_venta=%s,
            stock=%s, stock_minimo=%s, fecha_ingreso=%s WHERE id=%s
        """, (
            data["codigo"], data["nombre"], data["descripcion"],
            data["categoria"], data["proveedor_id"] or None,
            data["precio_compra"], data["precio_venta"],
            data["stock"], data["stock_minimo"], data["fecha_ingreso"], id
        ))
        conn.commit()
        flash("Producto actualizado.", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error: {e}", "error")
    conn.close()
    return redirect(url_for("productos"))

@app.route("/productos/eliminar/<int:id>")
def eliminar_producto(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM productos WHERE id = %s", (id,))
    conn.commit()
    conn.close()
    flash("Producto eliminado.", "info")
    return redirect(url_for("productos"))

@app.route("/productos/filtrar")
def filtrar_productos():
    desde = request.args.get("desde", "")
    hasta = request.args.get("hasta", "")
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    query = """
        SELECT p.*, pr.nombre AS proveedor_nombre FROM productos p
        LEFT JOIN proveedores pr ON p.proveedor_id = pr.id
        WHERE 1=1
    """
    params = []
    if desde:
        query += " AND p.fecha_ingreso >= %s"
        params.append(desde)
    if hasta:
        query += " AND p.fecha_ingreso <= %s"
        params.append(hasta)
    query += " ORDER BY p.fecha_ingreso DESC"
    cur.execute(query, params)
    productos = cur.fetchall()
    conn.close()
    return render_template("productos.html", productos=productos, desde=desde, hasta=hasta)

@app.route("/productos/exportar")
def exportar_productos():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT p.codigo, p.nombre, p.categoria, pr.nombre AS proveedor,
               p.precio_compra, p.precio_venta, p.stock, p.stock_minimo, p.fecha_ingreso
        FROM productos p
        LEFT JOIN proveedores pr ON p.proveedor_id = pr.id
    """)
    productos = cur.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=productos[0].keys() if productos else [])
    writer.writeheader()
    writer.writerows(productos)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=catalogo_cantabra.csv"}
    )

# ─────────────────────────────────────────────
#  PEDIDOS
# ─────────────────────────────────────────────
@app.route("/pedidos")
def pedidos():
    estado = request.args.get("estado", "")
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    query = """
        SELECT p.*, c.nombre AS cliente_nombre
        FROM pedidos p
        LEFT JOIN clientes c ON p.cliente_id = c.id
        WHERE 1=1
    """
    params = []
    if estado:
        query += " AND p.estado = %s"
        params.append(estado)
    query += " ORDER BY p.fecha_pedido DESC"
    cur.execute(query, params)
    pedidos = cur.fetchall()
    conn.close()
    return render_template("pedidos.html", pedidos=pedidos, estado_filtro=estado)

@app.route("/pedidos/nuevo")
def nuevo_pedido():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, nombre FROM clientes ORDER BY nombre")
    clientes = cur.fetchall()
    cur.execute("SELECT id, codigo, nombre, precio_venta, stock FROM productos WHERE stock > 0 ORDER BY nombre")
    productos = cur.fetchall()
    # Generar número de pedido automático
    cur.execute("SELECT COUNT(*) AS total FROM pedidos")
    total = cur.fetchone()["total"]
    numero = f"PED-{date.today().year}-{str(total+1).zfill(3)}"
    conn.close()
    return render_template("nuevo_pedido.html", clientes=clientes, productos=productos, numero=numero)

@app.route("/pedidos/guardar", methods=["POST"])
def guardar_pedido():
    data = request.form
    conn = get_connection()
    cur = conn.cursor()
    try:
        productos_ids = request.form.getlist("producto_id[]")
        cantidades = request.form.getlist("cantidad[]")
        precios = request.form.getlist("precio_unitario[]")

        total = sum(float(cantidades[i]) * float(precios[i]) for i in range(len(productos_ids)))

        cur.execute("""
            INSERT INTO pedidos (numero_pedido, cliente_id, fecha_pedido, estado, total, notas)
            VALUES (%s, %s, %s, 'pendiente', %s, %s)
        """, (data["numero_pedido"], data["cliente_id"], data["fecha_pedido"], total, data.get("notas","")))

        pedido_id = cur.lastrowid

        for i in range(len(productos_ids)):
            subtotal = float(cantidades[i]) * float(precios[i])
            cur.execute("""
                INSERT INTO detalle_pedido (pedido_id, producto_id, cantidad, precio_unitario, subtotal)
                VALUES (%s, %s, %s, %s, %s)
            """, (pedido_id, productos_ids[i], cantidades[i], precios[i], subtotal))
            # Descontar stock
            cur.execute("UPDATE productos SET stock = stock - %s WHERE id = %s", (cantidades[i], productos_ids[i]))

        conn.commit()
        flash("Pedido registrado correctamente.", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error al guardar pedido: {e}", "error")
    conn.close()
    return redirect(url_for("pedidos"))

@app.route("/pedidos/<int:id>")
def detalle_pedido(id):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT p.*, c.nombre AS cliente_nombre, c.email, c.telefono, c.direccion
        FROM pedidos p LEFT JOIN clientes c ON p.cliente_id = c.id
        WHERE p.id = %s
    """, (id,))
    pedido = cur.fetchone()
    cur.execute("""
        SELECT dp.*, pr.nombre AS producto_nombre, pr.codigo
        FROM detalle_pedido dp
        LEFT JOIN productos pr ON dp.producto_id = pr.id
        WHERE dp.pedido_id = %s
    """, (id,))
    detalles = cur.fetchall()
    conn.close()
    return render_template("detalle_pedido.html", pedido=pedido, detalles=detalles)

@app.route("/pedidos/actualizar-estado/<int:id>", methods=["POST"])
def actualizar_estado(id):
    estado = request.form["estado"]
    fecha_envio = request.form.get("fecha_envio") or None
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE pedidos SET estado=%s, fecha_envio=%s WHERE id=%s", (estado, fecha_envio, id))
    conn.commit()
    conn.close()
    flash("Estado del pedido actualizado.", "success")
    return redirect(url_for("detalle_pedido", id=id))

@app.route("/pedidos/exportar")
def exportar_pedidos():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT p.numero_pedido, c.nombre AS cliente, p.fecha_pedido,
               p.fecha_envio, p.estado, p.total, p.notas
        FROM pedidos p LEFT JOIN clientes c ON p.cliente_id = c.id
        ORDER BY p.fecha_pedido DESC
    """)
    pedidos = cur.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=pedidos[0].keys() if pedidos else [])
    writer.writeheader()
    writer.writerows(pedidos)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=pedidos_cantabra.csv"}
    )

if __name__ == "__main__":
    app.run(debug=True)
    