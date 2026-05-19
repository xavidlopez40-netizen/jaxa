import streamlit as st
import sqlite3
import qrcode
from io import BytesIO

# ================= CONFIGURACIÓN =================
st.set_page_config(
    page_title="SUPERMERCADO JAX",
    layout="wide"
)

# ================= BASE DE DATOS =================
conn = sqlite3.connect(
    "supermercado.db",
    check_same_thread=False
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS productos(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pasillo TEXT,
    producto TEXT,
    precio REAL,
    piezas INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS clientes(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero TEXT,
    saldo REAL
)
""")

conn.commit()

# ================= INSERTAR PRODUCTOS =================
cursor.execute("SELECT COUNT(*) FROM productos")

if cursor.fetchone()[0] == 0:

    datos_iniciales = [

        ("Limpieza","Detergente",5.50,20),
        ("Limpieza","Cloro",2.10,15),
        ("Limpieza","Jabon",1.80,25),

        ("Panaderia","Bolillo",0.50,50),
        ("Panaderia","Pastel",18.00,3),
        ("Panaderia","Donas",1.20,12),

        ("Lacteos","Leche",1.20,30),
        ("Lacteos","Queso",4.50,12),
        ("Lacteos","Yogurt",0.80,40),

        ("Carniceria","Pollo",5.00,10),
        ("Carniceria","Res",12.00,8),
        ("Carniceria","Cerdo",9.00,10),

        ("Frutas","Manzana",0.60,40),
        ("Frutas","Platano",0.30,50),
        ("Frutas","Uvas",4.00,15)

    ]

    cursor.executemany("""
    INSERT INTO productos(
        pasillo,
        producto,
        precio,
        piezas
    )
    VALUES(?,?,?,?)
    """, datos_iniciales)

    conn.commit()

# ================= INSERTAR CLIENTE =================
cursor.execute("SELECT COUNT(*) FROM clientes")

if cursor.fetchone()[0] == 0:

    cursor.execute("""
    INSERT INTO clientes(
        numero,
        saldo
    )
    VALUES(?,?)
    """, ("XXXX-9999",750.0))

    conn.commit()

# ================= VARIABLES =================
if "carrito" not in st.session_state:
    st.session_state.carrito = {}

if "total" not in st.session_state:
    st.session_state.total = 0.0

if "pasillo_actual" not in st.session_state:
    st.session_state.pasillo_actual = "Limpieza"

# ================= SALDO =================
cursor.execute("""
SELECT saldo
FROM clientes
LIMIT 1
""")

saldo_disponible = cursor.fetchone()[0]

# ================= TITULO =================
st.title("🛒 SUPERMERCADO JAX")

st.subheader(
    f"💳 Saldo disponible: ${saldo_disponible:.2f}"
)

# ================= RECARGAR SALDO =================
with st.expander("💰 Recargar saldo"):

    st.write(
        "Seleccione una cantidad rápida "
        "o escriba una personalizada"
    )

    colr1,colr2,colr3 = st.columns(3)

    if colr1.button("$100"):
        recarga = 100.0

    elif colr2.button("$300"):
        recarga = 300.0

    elif colr3.button("$500"):
        recarga = 500.0

    else:
        recarga = 0.0

    recarga_personalizada = st.number_input(
        "Cantidad personalizada",
        min_value=0.0,
        value=0.0,
        step=50.0
    )

    if recarga_personalizada > 0:
        recarga = recarga_personalizada

    if st.button(
        "Agregar saldo",
        type="primary"
    ):

        if recarga <= 0:

            st.warning(
                "Ingrese una cantidad válida."
            )

        else:

            nuevo_saldo = (
                saldo_disponible
                + recarga
            )

            cursor.execute("""
            UPDATE clientes
            SET saldo = ?
            """, (nuevo_saldo,))

            conn.commit()

            st.success(
                f"✅ Saldo actualizado: "
                f"${nuevo_saldo:.2f}"
            )

            st.balloons()

            st.rerun()

# ================= QR =================
with st.expander(
    "📱 Compartir App (Código QR)"
):

    url_publica = (
        "https://co47teccomksdslfig3vbo.streamlit.app/"
    )

    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4
    )

    qr.add_data(url_publica)

    qr.make(fit=True)

    img_qr = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    buf = BytesIO()

    img_qr.save(buf, format="PNG")

    byte_im = buf.getvalue()

    st.image(
        byte_im,
        caption="Escanea el QR",
        width=230
    )

st.write("---")

# ================= COLUMNAS =================
col1,col2,col3 = st.columns([1.5,2.5,2])

# ================= PASILLOS =================
with col1:

    st.markdown("### 🏬 PASILLOS")

    cursor.execute("""
    SELECT DISTINCT pasillo
    FROM productos
    """)

    lista_pasillos = [
        fila[0]
        for fila in cursor.fetchall()
    ]

    for pasillo in lista_pasillos:

        if st.button(
            pasillo,
            use_container_width=True
        ):

            st.session_state.pasillo_actual = pasillo

# ================= PRODUCTOS =================
with col2:

    st.markdown(
        f"### 📦 PRODUCTOS: "
        f"{st.session_state.pasillo_actual.upper()}"
    )

    cursor.execute("""
    SELECT producto,precio,piezas
    FROM productos
    WHERE pasillo = ?
    """, (
        st.session_state.pasillo_actual,
    ))

    productos_db = cursor.fetchall()

    opciones = [

        f"{p[0]} | "
        f"${p[1]:.2f} | "
        f"Quedan {p[2]} piezas"

        for p in productos_db
    ]

    seleccion = st.selectbox(
        "Seleccione un producto",
        opciones
    )

    if seleccion:

        producto_nombre = (
            seleccion.split(" |")[0]
        )

        for p in productos_db:

            if p[0] == producto_nombre:

                precio_u = p[1]
                piezas_u = p[2]

        if piezas_u <= 0:

            st.error(
                "Producto agotado"
            )

        else:

            cantidad = st.number_input(
                "¿Cuántas piezas?",
                min_value=1,
                max_value=piezas_u,
                value=1,
                step=1
            )

            if st.button(
                "Agregar al carrito",
                type="primary"
            ):

                subtotal = (
                    precio_u * cantidad
                )

                if (
                    st.session_state.total
                    + subtotal
                    > saldo_disponible
                ):

                    st.error(
                        "Saldo insuficiente."
                    )

                else:

                    cursor.execute("""
                    UPDATE productos
                    SET piezas = ?
                    WHERE producto = ?
                    """, (
                        piezas_u - cantidad,
                        producto_nombre
                    ))

                    conn.commit()

                    if (
                        producto_nombre
                        in st.session_state.carrito
                    ):

                        st.session_state.carrito[
                            producto_nombre
                        ]["cantidad"] += cantidad

                    else:

                        st.session_state.carrito[
                            producto_nombre
                        ] = {

                            "cantidad": cantidad,
                            "precio": precio_u,
                            "pasillo": (
                                st.session_state
                                .pasillo_actual
                            )

                        }

                    st.session_state.total += subtotal

                    st.success(
                        f"{producto_nombre} agregado."
                    )

                    st.rerun()

# ================= CARRITO =================
with col3:

    st.markdown("### 🛍️ CARRITO")

    if not st.session_state.carrito:

        st.caption(
            "El carrito está vacío."
        )

    else:

        for prod,info in list(
            st.session_state.carrito.items()
        ):

            subtotal_item = (
                info["cantidad"]
                * info["precio"]
            )

            st.write(
                f"**{prod}** | "
                f"{info['cantidad']} pzs | "
                f"${subtotal_item:.2f}"
            )

            if st.button(
                f"Devolver {prod}",
                key=f"btn_dev_{prod}"
            ):

                cursor.execute("""
                SELECT piezas
                FROM productos
                WHERE producto = ?
                """, (prod,))

                piezas_v = (
                    cursor.fetchone()[0]
                )

                cursor.execute("""
                UPDATE productos
                SET piezas = ?
                WHERE producto = ?
                """, (
                    piezas_v
                    + info["cantidad"],
                    prod
                ))

                conn.commit()

                st.session_state.total -= (
                    subtotal_item
                )

                del st.session_state.carrito[
                    prod
                ]

                st.rerun()

    st.write("---")

    st.markdown(
        f"### TOTAL: "
        f"${st.session_state.total:.2f}"
    )

    # ================= PAGAR =================
    if st.button(
        "PAGAR",
        use_container_width=True,
        type="secondary"
    ):

        if st.session_state.total <= 0:

            st.warning(
                "No hay productos."
            )

        else:

            nuevo_saldo = (
                saldo_disponible
                - st.session_state.total
            )

            cursor.execute("""
            UPDATE clientes
            SET saldo = ?
            """, (nuevo_saldo,))

            conn.commit()

            total_pagado = (
                st.session_state.total
            )

            st.session_state.carrito.clear()

            st.session_state.total = 0.0

            st.balloons()

            st.success(
                f"✅ Pago realizado.\n"
                f"Saldo restante: "
                f"${nuevo_saldo:.2f}"
            )

            st.download_button(
                "Descargar Ticket",
                data=(
                    f"SUPERMERCADO JAX\n\n"
                    f"TOTAL PAGADO: "
                    f"${total_pagado:.2f}"
                ),
                file_name="ticket.txt"
            )
