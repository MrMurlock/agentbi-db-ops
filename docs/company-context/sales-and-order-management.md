# Ventas y gestión de pedidos

Este documento explica cómo funciona el proceso comercial de la empresa: desde
que un cliente hace un pedido hasta que recibe lo que compró, y qué pasa si lo
devuelve.

---

## Los dos canales de venta

Toda venta se registra con el canal por el que se concretó:

- **Tienda**: el cliente compra en un local físico.
- **Online**: el cliente compra por internet.

El canal queda guardado en el pedido y permite comparar el comportamiento de
ambos. No hay más canales registrados en el sistema.

---

## Qué es un pedido

Un **pedido** es el registro de una venta. Contiene:

- Quién compró: un cliente registrado, o bien los datos de una persona sin
  ficha de cliente (compra sin registro previo).
- Qué compró: las líneas de productos, cada una con cantidad, precio unitario y
  costo.
- Cuánto pagó: el monto neto, el descuento, el IVA, el despacho y el total.
- Por dónde se despachó: dirección, comuna, ciudad y región.
- En qué situación está.

Los datos del comprador y la dirección se guardan **dentro del pedido**, no sólo
en la ficha del cliente. Esto protege el histórico: si después cambian los datos
de un cliente, las ventas anteriores siguen mostrando lo que efectivamente se
vendió y a dónde se envió.

**Consecuencia práctica:** para analizar ventas por región hay que usar la
región de despacho que tiene el pedido. La región de la ficha del cliente puede
ser distinta y no representa dónde llegó el producto.

---

## El ciclo de vida de un pedido

Un pedido pasa por distintas situaciones a medida que avanza la operación:

1. **Pendiente**: el pedido quedó registrado, aún sin confirmar.
2. **Confirmada**: ya tiene sus productos y montos definidos.
3. **Pagada**: el cliente pagó. Queda registrada la fecha de pago.
4. **En proceso**: el pago está confirmado y la preparación del despacho
   comenzó.
5. **Despachada**: los productos salieron hacia el cliente.
6. **Entregada**: el cliente recibió los productos.

El sistema también contempla los estados **Cancelada** y **Completada**, pero en
la operación registrada no aparecen pedidos en esas situaciones.

### Distinción clave: pedido registrado no es lo mismo que venta concretada

Esto es importante al revisar resultados:

- Un pedido **pendiente, confirmado o en proceso** es una venta que aún no está
  resuelta: todavía no se ha cobrado o todavía no se ha despachado.
- Un pedido recién se convierte en **venta efectiva** cuando queda **pagado**.
- Y la operación comercial se **cierra** cuando queda **entregado**.

Contar todos los pedidos como ventas puede sobreestimar lo efectivamente
facturado. Conviene revisar los montos según el estado en que estén.

---

## Cómo se calcula el monto de un pedido

El monto final de un pedido se compone de:

- **Monto neto**: lo que cuestan los productos, ya con descuento aplicado.
- **Descuento**: rebaja sobre el monto neto. Se aplica **a nivel del pedido
  completo**, no producto por producto. Cada línea del pedido mantiene su precio
  de lista.
- **IVA**: 19% calculado sobre el monto neto ya descontado.
- **Despacho**: el valor del envío, o cero cuando la compra supera el monto
  mínimo definido para despachar sin costo.
- **Total**: la suma de todo lo anterior.

**Consecuencia práctica:** al revisar la rentabilidad por producto, cada línea
trabaja con el precio de lista y el costo de esa fecha. El descuento del pedido
no está repartido entre las líneas, de modo que el margen por línea puede verse
levemente mejor de lo que realmente fue esa venta.

---

## Los pagos

Cada pago registra el medio usado, el monto, la fecha y un identificador de
transacción. Los medios disponibles son:

- Webpay
- MercadoPago
- Tarjeta de crédito
- Tarjeta de débito
- Transferencia bancaria
- Efectivo
- Otros

Un pedido puede tener más de un pago, aunque habitualmente se resuelve con uno
solo por el total.

El sistema contempla también estados de pago como autorizado, fallido, reembolsado
o parcialmente reembolsado. En la operación registrada, los pagos aparecen
simplemente como pagados.

---

## Los despachos

Una vez que el pedido está pagado, la empresa prepara el envío. Cada pedido
**se despacha completo**: no se envían partes de un pedido en momentos
distintos.

Para cada despacho se registra:

- El **transportista** encargado. La empresa trabaja con carriers externos:
  Correos de Chile, Starken, Bluexpress, Chilexpress, FedEx Chile y DHL Chile.
- El **número de seguimiento**, que permite rastrear el envío.
- La **fecha de despacho** y la **fecha de entrega**.
- El **costo del envío**.

Con esas dos fechas se puede medir cuánto tarda un envío, qué transportistas
cumplen mejor y cómo varían los tiempos según el destino.

**Consecuencia práctica:** el tiempo de entrega depende del destino. Los envíos
dentro de Santiago suelen ser los más rápidos y los de regiones más alejadas, los
más lentos. Comparar tiempos promedio entre transportistas sin considerar el
destino puede llevar a conclusiones equivocadas.

---

## Las devoluciones

Un cliente puede devolver total o parcialmente lo que compró. Cada devolución
queda asociada al pedido original y registra:

- Las **líneas devueltas** y qué productos y cantidades corresponden.
- El **monto a devolver** al cliente.
- El **motivo**, en texto libre.
- El **estado del producto devuelto**: nuevo, usado, dañado o defectuoso.

El sistema contempla que una devolución pase por las etapas de solicitada,
aprobada, recibida, completada o rechazada. En los datos actuales las
devoluciones registradas se encuentran en la etapa inicial de solicitud.

**Consecuencia práctica:** el estado del producto devuelto es información
valiosa. Un producto que vuelve como *defectuoso* o *dañado* no puede
revenderse, mientras que uno que vuelve como *nuevo* sí. En la operación
registrada, las devoluciones no generan un reingreso de los productos al stock,
por lo que el inventario no refleja esas unidades. Ver
[docs/company-context/inventory-management.md](./inventory-management.md).

---

## Vender sin cliente registrado

Una parte de las ventas se realiza **sin vincular a un cliente** de la base de
datos. Son compras donde el cliente no tiene ficha, o donde sólo se obtuvieron
los datos necesarios para despachar.

**Consecuencia práctica:** al analizar clientes, repetidos o preferencias, esas
ventas quedan fuera. No significan que el cliente sea nuevo cada vez: sólo que
no hay forma de agruparlas. Ver
[docs/company-context/company-profile.md](./company-profile.md).

---

## Lo que el sistema no registra

Conviene tener lo presente al interpretar los datos de ventas:

- **No hay vendedores.** No se sabe qué persona atendió cada venta, de modo que
  no se puede evaluar desempeño individual.
- **No hay cajas ni puntos de venta físicos** identificados dentro de la tienda.
- **No se registran cotizaciones ni pedidos pendientes de presupuesto**: sólo
  aparecen los pedidos efectivamente realizados.
