# Compras y proveedores

Este documento explica cómo la empresa se abastece de los productos que vende:
quiénes son sus proveedores, cómo se hace un pedido de compra y cómo se recibe la
mercadería.

---

## El rol de los proveedores

Un **proveedor** es una empresa de la que la empresa compra productos para
revender. Cada proveedor queda registrado con su razón social, RUT, correo y
teléfono de contacto, y con un estado que indica si está **activo** o no.

Los proveedores de la empresa son empresas chilenas del rubro tecnológico.

---

## No todos los proveedores venden lo mismo

La empresa trabaja con varios proveedores y **cada uno surte productos
distintos**. Un pedido de compra se hace siempre a un único proveedor, e incluye
varios productos de los que ese proveedor maneja.

Esto quiere decir que el catálogo de la empresa no depende de una sola fuente:
un mismo producto puede comprarse a más de un proveedor.

---

## Cada producto tiene una fuente principal

Para cada combinación de **producto y proveedor** se registra:

- El **costo de compra** que ese proveedor cobra por ese producto.
- El **plazo de entrega esperado**, en días, desde que se hace el pedido hasta
que la mercadería llega.
- Una marca que indica cuál es el proveedor **principal** de ese producto, es
decir, la fuente habitual de compra.

**Consecuencia práctica:** el costo de un producto no es un único valor. Si se
compra a proveedores distintos, el costo cambia, y con él el margen. Al comparar
rentabilidad entre períodos conviene revisar con qué proveedor se compró.

El plazo de entrega esperado está registrado **producto por producto y proveedor
por proveedor**, no como un plazo general del proveedor. Un mismo proveedor puede
tener plazos distintos según el producto.

---

## El ciclo de una compra

Una compra se materializa en un **pedido de compra** (también llamado orden de
compra), que es el documento con el que la empresa le pide mercadería a un
proveedor. Contiene:

- A qué proveedor se le compra.
- Los productos y cantidades pedidas.
- El costo unitario de cada uno.
- El monto neto, el IVA (19%) y el total. Todas las compras se registran en
  pesos chilenos (CLP).
- Las fechas clave del proceso: cuándo se emitió el pedido, para cuándo se
  esperaba la mercadería y cuándo se recibió efectivamente.

### Los estados de un pedido de compra

Un pedido de compra avanza por distintas situaciones:

1. **Borrador**: el pedido está en preparación, aún no se envía al proveedor.
2. **Enviada**: ya se cursó al proveedor.
3. **Confirmada**: el proveedor aceptó el pedido.
4. **Recibida parcialmente**: llegó sólo una parte de lo pedido.
5. **Recibida**: llegó todo lo pedido.
6. **Cancelada**: el pedido se anuló.

El sistema contempla todos estos estados. En la operación registrada, los pedidos
de compra figuran como recibidos, con su fecha de recepción correspondiente.

**Consecuencia práctica:** los pedidos de compra registrados corresponden a
compras cuya mercadería efectivamente llegó. Los montos de compra se pueden leer
como gasto real de mercadería.

---

## La recepción de mercadería

Cuando la mercadería llega, se registra una **recepción** que indica:

- A qué pedido de compra corresponde.
- En qué **ubicación** ingresó: la bodega central o alguna de las tiendas.
- La fecha en que se recibió.

La recepción es el momento en que la mercadería pasa a ser stock de la empresa y
queda disponible para vender. Cada recepción genera los correspondientes
movimientos de entrada en el inventario, que se describen en
[docs/company-context/inventory-management.md](./inventory-management.md).

---

## Cada cuánto compra la empresa

La empresa compra de forma **periódica**, para ir reponiendo el stock que se vendió.
Un mismo ciclo de compra puede incluir pedidos a distintos proveedores.

El sistema no define una política de reposición automática: no hay un nivel
mínimo de stock que dispare una compra, ni una cantidad fija de pedido. Las
compras se generan según la necesidad de abastecimiento que la empresa determine.
Si existe una regla interna de reposición, no está registrada en el sistema.

---

## Lo que el sistema no registra

- **No hay condiciones de pago a proveedores.** No se registran plazos de pago,
  créditos, ni cuentas por pagar. Sólo se sabe cuánto se compró y a quién.
- **No hay evaluaciones de desempeño de proveedores.** El plazo de entrega
  esperado es un dato de referencia, no un compromiso verificado.
- **No hay recepción parcial por producto.** Una recepción cubre el pedido
  completo, por lo que no se puede registrar que un producto llegó completo y
  otro quedó pendiente.
