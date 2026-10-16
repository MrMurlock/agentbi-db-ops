# Model

Hay dos decisiones del script que conviene dejar explícitas.

Primero, `stock_movement.quantity` es firmado: positivo significa entrada y negativo salida. Así, para obtener stock histórico, conceptualmente basta con sumar movimientos:

```sql
SELECT
    product_id,
    warehouse_id,
    SUM(quantity) AS quantity_on_hand
FROM stock_movement
GROUP BY product_id, warehouse_id;
```

Mientras `stock` funciona como estado materializado actual para que la aplicación no tenga que recalcular todo el ledger en cada consulta.

Segundo, mantuve `reference_type/reference_id` en `stock_movement` deliberadamente. No conviene convertir eso en cinco FK diferentes para un proyecto de este tamaño. Un movimiento puede originarse en una compra, venta, devolución, ajuste o transferencia. Para la simulación es suficiente conservar el origen y que el pipeline analítico lo interprete.

Hay una omisión deliberada respecto del modelo anterior: `shipment_item`. Estamos asumiendo que una orden se despacha completa. Igualmente `shipment` permite calcular KPI de fulfillment y tiempos de despacho sin agregar otra relación.

También mantuve `track_serial` en `product`, aunque no existe todavía una tabla `serial_number`. Lo dejaría fuera de la primera simulación; cuando diseñemos los datos sintéticos podremos decidir simplemente que determinados productos tengan ese flag activo, sin tener que implementar trazabilidad por número de serie.