# Gestión de inventario

Este documento explica qué es el inventario para la empresa, cómo se sabe cuánto
hay de cada producto y qué movimientos hacen que el stock suba o baje.

---

## Qué es el inventario

El inventario es la **mercadería que la empresa tiene disponible para vender**.
Como la empresa compra productos para revenderlos, el inventario es a la vez su
principal inversión y su fuente de ingresos.

La empresa maneja el stock **producto por producto y ubicación por ubicación**.
No es lo mismo lo que hay en la bodega central que lo que hay en cada tienda:
son stocks distintos del mismo producto.

---

## Las ubicaciones

La empresa cuenta con cuatro ubicaciones:

| Tipo | Ubicación |
|------|-----------|
| Bodega central | Bodega Central |
| Tienda | Tienda Santiago |
| Tienda | Tienda Viña del Mar |
| Tienda | Tienda Concepción |

La **bodega central** es el punto principal de almacenamiento. Las tiendas
también mantienen stock propio para atender a sus clientes.

---

## Stock disponible y stock reservado

Para cada producto en cada ubicación se registran dos cifras:

- **Stock disponible**: la cantidad de unidades que hay físicamente.
- **Stock reservado**: unidades separadas para una operación en curso, que por
  eso no deberían ofrecerse a otros clientes.

La cantidad de stock que realmente se puede vender es el disponible menos el
reservado.

**Consecuencia práctica:** en la operación registrada, el stock reservado
permanece en cero, de modo que el stock disponible para la venta coincide con el
stock físico. Si en el futuro la empresa empieza a reservar unidades, este dato
pasará a ser relevante.

---

## El libro de movimientos

Todo cambio en el stock queda registrado como un **movimiento**, y cada
movimiento indica si fue una **entrada** o una **salida**:

- Cantidad **positiva**: entró mercadería.
- Cantidad **negativa**: salió mercadería.

Cada movimiento queda asociado a un producto, una ubicación, una fecha y un
costo unitario. Además, se guarda **qué operación lo originó**, de modo que se
puede rastrear un cambio de stock hasta la venta o la compra que lo produjo.

Los tipos de movimiento que el sistema reconoce son:

| Movimiento | Qué representa |
|------------|----------------|
| **Compra** | Ingreso de mercadería comprada a un proveedor |
| **Venta** | Salida de mercadería por una venta concretada |
| **Devolución** | Reingreso de un producto que un cliente devolvió |
| **Transferencia (entrada)** | Llegada de mercadería desde otra ubicación de la empresa |
| **Transferencia (salida)** | Envío de mercadería hacia otra ubicación de la empresa |
| **Ajuste** | Corrección del stock, usado también para registrar el stock inicial |
| **Daño** | Baja de mercadería por rotura, deterioro o falla |

---

## Cómo se relaciona el libro de movimientos con el stock

El sistema mantiene dos cosas vinculadas:

1. El **libro de movimientos**: el historial completo, operación por operación.
2. El **stock actual**: la cifra consolidada por producto y ubicación.

El stock actual se obtiene de sumar todos los movimientos de ese producto en esa
ubicación. Sirve para no tener que recalcular todo el historial cada vez que se
necesita saber cuánto hay.

**Consecuencia práctica:** ambas fuentes deben coincidir. Si alguna vez el stock
actual de un producto no cuadra con la suma de sus movimientos, hay un error de
registro que conviene revisar.

---

## Las transferencias entre ubicaciones

La empresa puede mover mercadería de una ubicación a otra. Cada transferencia
queda registrada como **dos movimientos**: una salida en el origen y una entrada
en el destino.

Esto permite que una ubicación con unidades de sobra apoye a otra que se está
quedando sin stock.

---

## El stock inicial

El stock con el que parte la operación queda registrado como un **ajuste**, sin
vincularlo a ninguna compra ni venta. Corresponde al inventario que la empresa ya
tenía antes de que el sistema comenzara a registrar movimientos.

---

## Cómo entra y sale la mercadería

En términos simples, el stock de un producto sube y baja así:

- **Sube** cuando llega mercadería de un proveedor (compra), cuando un cliente
  devuelve un producto (devolución) o cuando otra ubicación le envía unidades
  (transferencia de entrada).
- **Baja** cuando se vende el producto, cuando se envía a otra ubicación
  (transferencia de salida) o cuando se da de baja por daño.

Estas son las reglas del modelo. Qué ocurre en la práctica con cada tipo de
movimiento se detalla en la sección siguiente.

---

## Particularidades a tener en cuenta

Estas situaciones afectan cómo se deben leer los datos de inventario:

- **Las ventas se descuentan siempre de la bodega central.** Las salidas por
  venta se registran en la bodega central, sin importar si el cliente compró en
  tienda o por internet. El stock de las tiendas sólo cambia por transferencias y
  ajustes. Por eso, el stock de una tienda no refleja lo que efectivamente se
  vendió en ella, y no permite detectar quiebres de stock locales.

- **Las devoluciones no reingresan al stock.** Aunque el sistema reconoce la
  devolución como un movimiento de entrada, en la operación registrada las
  devoluciones no generan ese movimiento. Un producto devuelto sigue figurando
  como salido del stock. Ver
  [docs/company-context/sales-and-order-management.md](./sales-and-order-management.md).

- **No se registran daños.** El sistema reconoce el movimiento por daño, pero en
  la operación registrada no aparece ninguno. La mercadería dañada o defectuosa
  no queda dada de baja del stock.

- **El stock no puede quedar negativo.** El sistema impide que una operación
  deje un producto con stock negativo, de modo que no deberían aparecer cifras
  bajo cero.

---

## Cómo se compra la mercadería

El stock sube principalmente por las compras a proveedores. Cada recepción de
mercadería genera un movimiento de entrada por cada producto recibido, vinculado
a la compra que lo originó. El detalle de las compras se explica en
[docs/company-context/purchasing-and-suppliers.md](./purchasing-and-suppliers.md).

---

## Lo que el sistema no registra

- **No hay conteos físicos ni inventarios cíclicos.** No se registran tomas de
  inventario ni conciliaciones entre el stock del sistema y el stock real de la
  bodega.
- **No hay ubicaciones dentro de una bodega.** El stock se lleva por ubicación
  general (bodega central o tienda), no por pasillo, estante o posición.
- **No hay trazabilidad por número de serie.** Aunque el modelo prevé la
  posibilidad de seguir ciertos productos por serie, ningún producto tiene
  activada esa opción en los datos actuales.
