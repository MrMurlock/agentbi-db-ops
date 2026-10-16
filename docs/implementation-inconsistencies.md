# Inconsistencias y vacíos encontrados en la implementación

Este documento registra un conjunto de observaciones detectadas al revisar el
esquema, los generadores y los datos actuales de la base de datos operativa.

Su propósito es servir de respaldo para futuras mejoras del sistema. **No es
documentación de negocio**: describe el comportamiento real del código y del
modelo de datos, incluyendo sus limitaciones, y por eso se mantiene en `docs/`
junto a la documentación técnica del modelo (`model.md`, `model.sql`).

Las inconsistencias están numeradas para poder referenciarlas. Cada una indica
dónde se observa el problema y qué habría que definir o corregir.

---

## 1. Conflicto de nombres en las bodegas

**Dónde se observa:** `src/ops_db/config.py` (`WAREHOUSES`) y
`src/ops_db/schema.sql` (datos semilla).

La configuración declara cuatro ubicaciones:

| code | nombre en `config.py` | nombre en `schema.sql` |
|------|----------------------|------------------------|
| `CENTRAL` | Bodega Central Santiago | Bodega Central |
| `STORE-SCL` | Tienda Santiago Centro | Tienda Santiago |
| `STORE-VIA` | Tienda Viña del Mar | — |
| `STORE-CON` | Tienda Concepción | — |

**Qué ocurre:** `schema.sql` crea primero `Bodega Central` y `Tienda Santiago`.
Después, `InventoryGenerator._ensure_warehouses()` revisa si el código existe
antes de insertar, de modo que las dos primeras ubicaciones conservan el nombre
del esquema y sólo se agregan las dos tiendas restantes. El resultado efectivo es
una mezcla de ambos orígenes.

**Impacto:** el nombre de una ubicación depende del orden de ejecución, no de una
fuente única. Si se regenera la base de datos con otro flujo, los nombres pueden
cambiar.

**Pendiente:** definir una única fuente de verdad para el nombre de cada
ubicación y alinear `config.py` con `schema.sql`.

---

## 2. Estados declarados que el código nunca produce

El esquema declara varios estados vía `CHECK` que ninguna ruta de código
alcanza. En los datos actuales, ninguna fila presenta estos valores:

| Tabla | Columna | Estados nunca usados |
|-------|---------|----------------------|
| `sales_order` | `status` | `CANCELLED`, `COMPLETED` |
| `payment` | `status` | `AUTHORIZED`, `FAILED`, `REFUNDED`, `PARTIALLY_REFUNDED` |
| `return_order` | `status` | `APPROVED`, `RECEIVED`, `COMPLETED`, `REJECTED` |
| `purchase_order` | `status` | `DRAFT`, `PARTIALLY_RECEIVED`, `CANCELLED` |
| `shipment` | `status` | `PREPARING`, `CANCELLED` |
| `goods_receipt` | `status` | `CANCELLED` |

**Qué ocurre:** por ejemplo, `OrderGenerator` inserta la orden como `PENDING`,
luego la actualiza a `CONFIRMED` al calcular los totales, después a `PAID` al
registrar el pago y finalmente `FulfillmentGenerator` la mueve a `PROCESSING`,
`SHIPPED` o `DELIVERED`. `cancelled_at` existe en la tabla pero ningún código lo
escribe.

**Impacto:** los estados son hipotéticos. Cualquier reporte o panel que filtre o
agrupe por ellos devolverá cero filas, y el modelo sugiere capacidades de
cancelación, rechazo o reembolso que en la práctica no existen.

**Pendiente:** decidir si se implementan las transiciones faltantes o si se
restringen los `CHECK` al conjunto realmente soportado.

---

## 3. Recepción parcial de mercadería no representable

**Dónde se observa:** `purchase_order.status` declara `PARTIALLY_RECEIVED`, pero
no existe una tabla `goods_receipt_item` ni `purchase_receipt_item`.

**Qué ocurre:** `InventoryGenerator._generate_purchase_order_cycle()` crea la
orden de compra con sus líneas, genera una recepción para toda la orden y marca
la orden como `RECEIVED`. La recepción se registra a nivel de orden, no por
línea: no hay forma de indicar que un producto llegó completo y otro parcial o
pendiente.

**Impacto:** el estado `PARTIALLY_RECEIVED` no se puede materializar con el
modelo actual. Cada recepción es siempre total.

**Pendiente:** agregar líneas de recepción, o eliminar el estado intermedio del
`CHECK`.

---

## 4. Las ventas siempre se descuentan de la bodega central

**Dónde se observa:**
`InventoryGenerator.generate_sales_stock_movements()`.

**Qué ocurre:** la función selecciona `warehouse_id` con el código `CENTRAL` y
registra ahí todas las salidas por venta, sin considerar el canal de la orden ni
la ubicación de despacho. Las transferencias (`generate_stock_transfers()`) sí
mueven stock entre ubicaciones, pero son el único mecanismo que alimenta a las
tiendas.

**Impacto:** el stock por tienda no refleja lo que efectivamente se vendió en
esa tienda. Un análisis de stock disponible por sucursal, o de quiebre de stock
local, no es confiable con los datos actuales.

**Pendiente:** definir de qué ubicación sale la mercadería según el canal o la
orden, y registrar la salida contra esa ubicación.

---

## 5. Las devoluciones no generan movimiento de inventario

**Dónde se observa:** `OrderGenerator._generate_return()` y
`stock_movement.movement_type`.

**Qué ocurre:** `stock_movement.movement_type` acepta `RETURN` y `DAMAGE`, pero
`OrderGenerator` sólo inserta filas en `return_order` y `return_item`. Nunca
crea el movimiento de inventario de reingreso ni la actualización de `stock`.
En los datos actuales no existe ninguna fila con `movement_type = 'RETURN'`.

**Impacto:** un producto devuelto no vuelve a estar disponible para la venta, y
`return_item.condition` (que distingue `NEW`, `USED`, `DAMAGED`, `DEFECTIVE`) no
tiene consecuencia sobre el inventario. La pérdida por productos dañados o
defectuosos no queda registrada en el stock.

**Pendiente:** definir qué ocurre con el stock en cada condición de devolución y
generar el movimiento correspondiente, o al menos el de daño/pérdida.

---

## 6. `quantity_reserved` permanentemente en cero

**Dónde se observa:** `stock.quantity_reserved` y
`DatabaseManager.apply_stock_movement()`.

**Qué ocurre:** el campo existe y el esquema impone
`quantity_reserved <= quantity_on_hand`, pero ninguna ruta de código lo
modifica: siempre queda en 0. Tanto la creación de stock inicial como los
movimientos de compra, venta y transferencia escriben sólo `quantity_on_hand`.

**Impacto:** la noción de stock reservado (separado para una orden en curso, por
ejemplo) no está operativa. El stock disponible calculado como
`quantity_on_hand - quantity_reserved` coincide siempre con `quantity_on_hand`.

**Pendiente:** decidir si se implementa la reserva o si se retira la columna.

---

## 7. `sales_order_item.discount_amount` permanentemente en cero

**Dónde se observa:** `OrderGenerator._generate_order_items()`.

**Qué ocurre:** el descuento se calcula y se aplica a nivel de orden: se
descuenta del subtotal, se almacena en `sales_order.discount_amount` y se
recalcula el IVA sobre el subtotal ya descontado. En cada línea,
`item_discount` se define como `0` y se inserta así.

**Impacto:** no es posible saber qué línea de una orden con descuento lo
originó. El análisis de rentabilidad por producto usa `unit_price` y
`unit_cost` de la línea, que no reflejan el descuento real de esa venta.

**Pendiente:** decidir si el descuento debe distribuirse por línea o si se
documenta que la rebaja es siempre de orden.

---

## 8. Nota sobre `track_serial` y trazabilidad por serie

`product.track_serial` existe en el esquema y en `docs/model.md` se documenta
como una bandera deliberadamente mantenida. No hay tabla `serial_number`, el
generador siempre escribe `0`, y ningún código la lee.

**Estado:** conocido y aceptado según `model.md`. Se anota aquí sólo para que
quede junto al resto de vacíos del modelo.

---

## Decisiones de negocio pendientes de confirmación

Estos datos no se pueden establecer a partir del sistema. No son hechos
verificados y por eso no se afirman en la documentación de negocio. Quedan
registrados aquí para que la empresa los defina antes de incorporarlos a
cualquier documento formal.

- **Nombre de la empresa y forma legal.** El sistema no almacena razón social,
  RUT ni nombre de fantasía de la empresa misma. Los nombres de empresa que
  aparecen en los datos corresponden a proveedores y carriers externos.
- **Tamaño y estructura organizacional.** No hay información de cargos, equipos,
  áreas ni cantidad de trabajadores.
- **Alcance real de la red comercial.** El sistema registra cuatro ubicaciones
  (una bodega central y tres tiendas). No se puede confirmar si son toda la red
  o si existen locales adicionales que este sistema no cubre.
- **Canales de venta.** El sistema sólo reconoce tienda y online. Cualquier otro
  canal (marketplaces, venta telefónica, venta a empresas) no quedaría
  registrado.
- **Política de despacho sin costo.** El sistema aplica envío sin costo cuando el
  monto neto supera un umbral definido en la configuración. Corresponde a la
  empresa confirmar si ese umbral es una política comercial real o sólo una
  definición del sistema.
- **Política de reposición de stock.** La constante `REORDER_POINT` existe en
  `config.py` pero ningún código la utiliza. Por lo tanto no se puede establecer
  ninguna regla de reorden a partir del sistema.
- **Mecanismo de devolución de dinero.** `payment.status` contempla
  `REFUNDED` y `PARTIALLY_REFUNDED`, pero ninguna ruta de código produce esos
  estados, y el monto devuelto sólo vive en la línea de devolución, sin vínculo
  con un pago. No se puede determinar cómo se hace efectivo un reembolso.
- **Trazabilidad por número de serie.** `product.track_serial` existe pero está
  siempre desactivada y no hay tabla de números de serie.

---

## Relación con la documentación de negocio

La documentación de negocio en `docs/company-context/` se escribió usando como
fuente de verdad el esquema y los generadores. Cuando una de estas
inconsistencias afecta la lectura de los datos, la observación se menciona en el
documento de negocio correspondiente en términos operativos; el detalle técnico y
las correcciones propuestas quedan en este archivo.

En particular:

- El punto 4 (ventas descontadas siempre de la bodega central) se refleja en
  `docs/company-context/inventory-management.md`.
- Los puntos 5 y 6 (devoluciones sin movimiento de stock, reserva siempre en
  cero) se reflejan en `docs/company-context/inventory-management.md` y en
  `docs/company-context/sales-and-order-management.md`.
- El punto 7 (descuento siempre a nivel de orden) se refleja en
  `docs/company-context/sales-and-order-management.md`.
