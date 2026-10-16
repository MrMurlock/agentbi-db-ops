# Perfil de la empresa

Este documento describe qué hace la empresa y cómo opera su día a día, tal como
queda registrado en el sistema con el que trabaja.

No define misión, visión, valores ni objetivos estratégicos: eso se establecerá
por separado. Tampoco define políticas formales. Cuando algo no se puede
confirmar a partir del sistema, se indica cuáles datos podrían aclararlo.

---

## Qué hace la empresa

La empresa se dedica a la **venta de componentes de computadores y productos de
electrónica**. Su actividad comercial consiste en comprar estos productos a
proveedores, mantenerlos en stock y venderlos a clientes finales.

Opera en **Chile** y todas sus transacciones se registran en **pesos chilenos
(CLP)**.

---

## Cómo vende

La empresa atiende a sus clientes por **dos canales**, y cada venta queda
marcada con el canal por el que se concretó:

- **Tienda**: venta realizada en un local físico.
- **Online**: venta realizada a través de internet.

Los clientes pueden estar **registrados** en el sistema o no. Cuando una
persona compra sin estar registrada, la venta también queda registrada, aunque
sin vincularse a una ficha de cliente. En cada venta se guardan de todos modos
el nombre, RUT, datos de contacto y dirección de despacho de quien compró, de
modo que el histórico de la venta no depende de que la ficha del cliente siga
existiendo.

---

## Dónde opera

El sistema reconoce **cuatro ubicaciones físicas**:

- Una **bodega central**, que es el punto principal de almacenamiento.
- Tres tiendas: **Santiago**, **Viña del Mar** y **Concepción**.

Cada ubicación se identifica con un código y un nombre, y se distingue entre
bodegas y tiendas.

---

## A dónde llega

Aunque la empresa tiene presencia física en Santiago, Viña del Mar y Concepción,
**vende a todo Chile**. Los clientes están distribuidos en las 16 regiones del
país, y cada venta registra la región, comuna y ciudad de despacho.

Esto quiere decir que una parte relevante del negocio consiste en despachar
productos a comunas donde la empresa no tiene local, usando carriers de
transporte.

---

## Cómo se pagan las ventas

El sistema acepta varios medios de pago: Webpay, MercadoPago, tarjeta de crédito,
tarjeta de débito, transferencia bancaria, efectivo y otros.

Un mismo pedido puede tener más de un pago asociado, aunque en la operación
habitual cada venta se concreta con un único pago por el total.

---

## Qué actividades están representadas en el sistema

El sistema cubre el ciclo comercial completo de la empresa:

1. **Catálogo de productos**: qué se vende, a qué familia pertenece, de qué
   marca es, cuánto cuesta y a cuánto se vende.
2. **Gestión de clientes**: quiénes son los clientes registrados, dónde viven y
   cómo contactarlos.
3. **Ventas**: los pedidos que toman los clientes, sus productos, sus montos y
   su estado de avance.
4. **Cobranzas**: los pagos que se reciben por cada venta.
5. **Despachos**: el envío de los productos al cliente, con transportista,
   número de seguimiento y fecha de entrega.
6. **Devoluciones**: los pedidos que los clientes devuelven y cómo se resuelven.
7. **Compras**: los pedidos que la empresa hace a sus proveedores para reponer
   mercadería.
8. **Recepción de mercadería**: el ingreso de lo comprado a la bodega.
9. **Inventario**: cuánto hay de cada producto, en qué ubicación, y todos los
   movimientos que hacen subir o bajar ese stock.

Cada una de estas actividades se explica con más detalle en sus documentos
correspondientes.

---

## Cómo gana dinero la empresa

Cada producto tiene un **costo** (lo que a la empresa le cuesta obtenerlo) y un
**precio de venta**. La diferencia entre ambos es el margen comercial.

Un detalle importante para entender la rentabilidad: en cada línea de venta se
guarda el costo que el producto tenía **en esa fecha**. Por eso el margen de una
venta antigua se calcula correctamente aunque el costo del producto haya subido
después.

---

## Qué queda fuera del sistema

Hay información que un sistema de este tipo podría manejar y que aquí no está
registrada. Conviene tenerlo presente al interpretar los datos:

- **No hay registro de personal.** El sistema no identifica quién atendió una
  venta, quién recibió una compra ni quién autorizó una devolución.
- **No hay condiciones de pago con proveedores**: no se registran plazos,
  créditos ni cuentas por pagar.
- **No hay trazabilidad por número de serie** de los productos.

Los aspectos de la empresa que el sistema no permite confirmar (por ejemplo, su
nombre legal, su tamaño o el alcance real de su red comercial) se documentan
aparte, en [docs/implementation-inconsistencies.md](../implementation-inconsistencies.md),
para no confundir una decisión pendiente con un hecho establecido.
