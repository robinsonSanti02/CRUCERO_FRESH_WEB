from bs4 import BeautifulSoup
from pathlib import Path
old=Path('/mnt/data/proedit/templates/carta.html').read_text()
soup=BeautifulSoup(old,'html.parser')
icons=['🐟','⭐','🥛','🍋','🦀','🍽️','🍲','🍚','🦑','🍛','🥤']
menu=[]
for i,cat in enumerate(soup.select('.categoria-carta')):
    title=cat.h3.get_text(strip=True)
    items=[]
    for it in cat.select('.menu-item'):
        name=it.select_one('span').get_text(strip=True)
        strong=it.select_one('strong').get_text(strip=True)
        btn=it.select_one('button')
        onclick=btn.get('onclick') if btn else ''
        items.append((name,strong,onclick))
    slug='sec'+str(i)
    menu.append((slug, icons[i], title, items))

nav='\n'.join([f'<a href="#{slug}">{icon} {title.title()}</a>' for slug,icon,title,items in menu])
sections=[]
for slug,icon,title,items in menu:
    half=(len(items)+1)//2
    rows=[]
    for name,price,onclick in items:
        rows.append(f'''<article class="pro-menu-item">
            <div class="dish-info"><h4>{name}</h4><p>Preparado al estilo Crucero Fresh, con sazón marina peruana.</p></div>
            <div class="dish-action"><strong>{price}</strong><button onclick="{onclick}">Agregar</button></div>
        </article>''')
    sections.append(f'''<section id="{slug}" class="pro-category">
        <div class="pro-category-title"><span>{icon}</span><div><small>Categoría</small><h3>{title}</h3></div></div>
        <div class="pro-menu-list">{''.join(rows)}</div>
    </section>''')
sections='\n'.join(sections)

html=f'''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Carta Premium | Crucero Fresh</title>
    <link rel="stylesheet" href="{{{{ url_for('static', filename='style.css') }}}}">
</head>
<body class="carta-page pro-carta-page">
<header class="pro-hero">
    <nav class="navbar pro-navbar">
        <a class="logo-box logo-link" href="{{{{ url_for('inicio') }}}}">
            <img src="{{{{ url_for('static', filename='img/logo.png') }}}}" alt="Logo Crucero Fresh">
            <div><h1>Crucero Fresh</h1><p>Restaurant Cevichería</p></div>
        </a>
        <div class="nav-links">
            <a href="{{{{ url_for('inicio') }}}}">Inicio</a>
            <a href="{{{{ url_for('carta') }}}}">Carta</a>
            <a href="#pedido-panel">Carrito <span id="nav-cart-count" class="nav-cart-count">0</span></a>
            <a href="{{{{ url_for('login') }}}}">Admin</a>
        </div>
    </nav>
    <div class="pro-hero-content">
        <div class="pro-badge">🌊 Carta marina oficial</div>
        <h2>Una carta fresca, elegante y lista para pedir</h2>
        <p>Ceviches, rondas, sopas marinas, arroces, criollos y bebidas con el sabor peruano de Crucero Fresh.</p>
        <div class="pro-hero-actions"><a href="#carta" class="btn btn-primary">Explorar carta</a><a href="#pedido-panel" class="btn btn-secondary">Ver pedido</a></div>
    </div>
</header>

<main class="pro-main" id="carta">
    <section class="pro-intro-card">
        <div><span>CRUCERO FRESH</span><h2>Carta completa</h2><p>Selecciona tus platos favoritos y agrégalos al pedido con un clic.</p></div>
        <div class="pro-stats"><strong>86+</strong><small>opciones marinas y criollas</small></div>
    </section>

    <nav class="category-pills" aria-label="Categorías de la carta">
        {nav}
    </nav>

    <div class="pro-layout">
        <div class="pro-menu-column">
            {sections}
        </div>
        <aside id="pedido-panel" class="pro-cart-panel carrito">
            <div class="carrito-top"><div><span>Pedido online</span><h2>🛒 Tu pedido</h2><p>Agrega platos y envía el pedido por WhatsApp.</p></div></div>
            <div id="items-carrito" class="items-carrito"><p class="vacio">Tu carrito está vacío.</p></div>
            <div class="pedido-datos">
                <input id="cliente" type="text" placeholder="Tu nombre">
                <input id="direccion" type="text" placeholder="Dirección o referencia">
            </div>
            <div class="total-box"><h3>Total</h3><strong>S/<span id="total">0.00</span></strong></div>
            <div class="carrito-actions">
                <button class="btn-limpiar" onclick="vaciarCarrito()">Vaciar</button>
                <button class="btn-whatsapp" onclick="enviarWhatsApp()">Enviar por WhatsApp</button>
            </div>
        </aside>
    </div>
</main>

<a href="#pedido-panel" class="floating-cart">🛒<span id="floating-cart-count">0</span></a>
<footer><img src="{{{{ url_for('static', filename='img/logo.png') }}}}" alt="Logo Crucero Fresh"><h2>Crucero Fresh</h2><p>Restaurant Cevichería | El lugar ideal para toda la familia</p></footer>
<script src="{{{{ url_for('static', filename='script.js') }}}}"></script>
</body>
</html>
'''
Path('/mnt/data/proedit/templates/carta.html').write_text(html)
