let carrito = JSON.parse(localStorage.getItem("carritoCruceroFresh")) || [];

function formatoPrecio(valor) {
    return Number(valor).toFixed(2);
}

function guardarCarrito() {
    localStorage.setItem("carritoCruceroFresh", JSON.stringify(carrito));
}

function agregarCarrito(nombre, precio) {
    const producto = carrito.find(item => item.nombre === nombre);

    if (producto) {
        producto.cantidad += 1;
    } else {
        carrito.push({ nombre, precio: Number(precio), cantidad: 1 });
    }

    guardarCarrito();
    actualizarCarrito();
    mostrarAviso(`${nombre} agregado al carrito`);
}

function cambiarCantidad(index, cambio) {
    carrito[index].cantidad += cambio;

    if (carrito[index].cantidad <= 0) {
        carrito.splice(index, 1);
    }

    guardarCarrito();
    actualizarCarrito();
}

function eliminarDelCarrito(index) {
    carrito.splice(index, 1);
    guardarCarrito();
    actualizarCarrito();
}

function vaciarCarrito() {
    if (carrito.length === 0) return;

    if (confirm("¿Deseas vaciar el carrito?")) {
        carrito = [];
        guardarCarrito();
        actualizarCarrito();
    }
}

function actualizarCarrito() {
    const contenedor = document.getElementById("items-carrito");
    const totalTexto = document.getElementById("total");
    const navCount = document.getElementById("nav-cart-count");
    const floatingCount = document.getElementById("floating-cart-count");

    if (!contenedor || !totalTexto) return;

    contenedor.innerHTML = "";

    const total = carrito.reduce((suma, item) => suma + item.precio * item.cantidad, 0);
    const cantidadTotal = carrito.reduce((suma, item) => suma + item.cantidad, 0);

    if (carrito.length === 0) {
        contenedor.innerHTML = `<p class="vacio">Tu carrito está vacío.</p>`;
    } else {
        carrito.forEach((producto, index) => {
            contenedor.innerHTML += `
                <div class="carrito-item">
                    <div>
                        <span>${producto.nombre}</span>
                        <small>S/${formatoPrecio(producto.precio)} c/u</small>
                    </div>
                    <div class="cantidad-control">
                        <button onclick="cambiarCantidad(${index}, -1)">−</button>
                        <b>${producto.cantidad}</b>
                        <button onclick="cambiarCantidad(${index}, 1)">+</button>
                    </div>
                    <strong>S/${formatoPrecio(producto.precio * producto.cantidad)}</strong>
                    <button class="btn-eliminar" onclick="eliminarDelCarrito(${index})">Eliminar</button>
                </div>
            `;
        });
    }

    totalTexto.innerText = formatoPrecio(total);

    if (navCount) navCount.innerText = cantidadTotal;
    if (floatingCount) floatingCount.innerText = cantidadTotal;
}

function enviarWhatsApp() {
    if (carrito.length === 0) {
        alert("Agrega al menos un plato al carrito.");
        return;
    }

    const cliente = document.getElementById("cliente")?.value.trim();
    const direccion = document.getElementById("direccion")?.value.trim();
    const total = carrito.reduce((suma, item) => suma + item.precio * item.cantidad, 0);

    let mensaje = "Hola, quiero hacer este pedido:%0A%0A";

    carrito.forEach(producto => {
        mensaje += `- ${producto.cantidad} x ${producto.nombre} - S/${formatoPrecio(producto.precio * producto.cantidad)}%0A`;
    });

    mensaje += `%0ATotal: S/${formatoPrecio(total)}`;

    if (cliente) mensaje += `%0ANombre: ${encodeURIComponent(cliente)}`;
    if (direccion) mensaje += `%0ADirección/Referencia: ${encodeURIComponent(direccion)}`;

    const numero = "51923929202";
    window.open(`https://wa.me/${numero}?text=${mensaje}`, "_blank");
}

function mostrarAviso(texto) {
    let aviso = document.querySelector(".aviso-carrito");

    if (!aviso) {
        aviso = document.createElement("div");
        aviso.className = "aviso-carrito";
        document.body.appendChild(aviso);
    }

    aviso.textContent = texto;
    aviso.classList.add("visible");

    setTimeout(() => aviso.classList.remove("visible"), 1800);
}

document.addEventListener("DOMContentLoaded", actualizarCarrito);

function abrirCarritoMovil() {
    document.body.classList.add("cart-open");
}

function cerrarCarritoMovil() {
    document.body.classList.remove("cart-open");
}

document.addEventListener("keydown", function(event) {
    if (event.key === "Escape") cerrarCarritoMovil();
});
