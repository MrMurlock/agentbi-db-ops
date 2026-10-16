# Productos y servicios

Este documento describe qué ofrece la empresa a sus clientes y cómo está
organizada esa oferta.

---

## Una empresa de productos físicos

La empresa vende **productos físicos**, no servicios. Cada producto se comercializa
por unidad y queda identificado con un código único (SKU), su marca, su modelo y
una descripción comercial.

El sistema registra únicamente productos. Si el negocio real incluyera algún tipo
de servicio (instalaciones, soporte, armado de equipos), no quedaría reflejado en
estos datos.

---

## Las familias de productos

El catálogo se organiza en **tres grandes familias**, y dentro de cada una hay
subfamilias más específicas:

| Familia | Subfamilias |
|---------|-------------|
| **Componentes** | CPU, GPU, RAM, Storage |
| **Periféricos** | Mouse, Teclado |
| **Computadores** | Notebook |

### Componentes

Son las piezas que van dentro de un computador. Se venden a clientes que arman
o mejoran su propio equipo, y también a negocios que reparan equipos.

- **CPU (procesadores)**: el "cerebro" del computador. Ejemplos de marcas que
  maneja la empresa: Intel y AMD.
- **GPU (tarjetas gráficas)**: encargadas del procesamiento de imágenes, muy
  demandadas por quienes juegan o trabajan con diseño y video. Marcas: NVIDIA,
  AMD, ASUS y MSI.
- **RAM (memorias)**: determinan cuántas cosas puede hacer el equipo a la vez.
  Marcas: Kingston, Corsair, Crucial y G.Skill.
- **Storage (almacenamiento)**: discos donde se guarda la información. Incluye
  discos de estado sólido. Marcas: Samsung, Western Digital, Seagate y Kingston.

### Periféricos

Son los equipos que se conectan al computador y con los que el usuario
interactúa.

- **Mouse**: marcas como Logitech, Razer, Corsair y Redragon.
- **Teclados**: marcas como Logitech, Razer, Corsair y Keychron.

### Computadores

Equipos completos, listos para usar.

- **Notebooks**: marcas como Lenovo, HP, Dell, ASUS, Acer y Apple.

---

## Distinciones comerciales que importan

Las subfamilias no son sólo una clasificación técnica. Tienen comportamientos
comerciales distintos que conviene tener presentes al analizar el negocio:

- **Nivel de precio muy distinto entre familias.** Un CPU o una GPU tienen
  precios altos; un mouse o un teclado, precios bajos. Esto hace que el volumen
  de unidades vendidas y el monto facturado no se comporten igual en cada
  familia.
- **Distinto comportamiento frente a una devolución.** Un mouse dañado es un
  monto menor; una notebook defectuosa es una pérdida importante. Esto explica
  por qué una devolución de un producto caro pesa mucho más en el margen que
  varias de productos baratos.
- **Marcas disponibles según la familia.** Cada subfamilia tiene su propio
  conjunto de marcas, de modo que la marca de un producto dice inmediatamente a
  qué familia pertenece.

---

## El ciclo de vida de un producto

Cada producto del catálogo tiene un estado que indica si se sigue comercializando:

- **Activo**: se puede vender y se puede comprar a proveedores.
- **Inactivo**: no se está ofreciendo.
- **Descontinuado**: se dejó de vender.

Sólo los productos **activos** entran en ventas y compras nuevas. Los productos
que dejan de estarlo permanecen en el sistema, porque las ventas y compras
históricas siguen haciendo referencia a ellos.

---

## Costo, precio y margen

Cada producto tiene registrados dos montos:

- El **costo**: lo que cuesta obtenerlo (habitualmente lo que se paga al
  proveedor).
- El **precio de venta**: el valor al que se ofrece al cliente.

La diferencia entre ambos es el margen comercial. Es un dato que se registra
producto por producto, lo que permite comparar la rentabilidad de distintas
familias o marcas.

Un detalle importante: **el costo se guarda también en cada venta**, con el
valor que tenía en esa fecha. Por eso el margen de una venta antigua se calcula
correctamente aunque el costo del producto haya cambiado desde entonces.

Todos los precios se registran **sin incluir el IVA**. El IVA (19%) se calcula y
se registra como un monto separado en cada operación, tanto de venta como de
compra.

---

## Varios proveedores para un mismo producto

Un mismo producto puede comprarse a **más de un proveedor**, y para cada
combinación producto–proveedor se registra el costo de compra y el plazo de
entrega esperado. Uno de esos proveedores se marca como el **principal**, es
decir, la fuente habitual de ese producto.

Esto significa que el costo de un producto no es único: puede variar según con
qué proveedor se compre. El detalle de cómo funcionan las compras se explica en
[docs/company-context/purchasing-and-suppliers.md](./purchasing-and-suppliers.md).

---

## Impuestos

Todos los productos se registran con la tasa de IVA vigente (19%), tanto al
vender como al comprar. El sistema permite que un producto tenga una tasa
distinta, aunque en los datos actuales todos comparten la misma.
