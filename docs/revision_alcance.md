# Revisión del alcance

Revisor: Jorge Alejandro Erices Ramírez (autorrevisión)
Fecha: 2026-12-14

- Hallazgo 1 (criterio 4): CA-03 no especificaba qué debe devolver `fuentes` cuando la consulta está fuera del dominio de exploración geológica.
  Decisión: aceptado. Cambio: CA-03 ahora exige declarar explícitamente la falta de cobertura y devolver `fuentes` vacía.

- Hallazgo 2 (criterio 2): RF-06 (integración con software corporativo acQuire/Fusion) se dejó fuera de alcance para proteger el margen de 4 h de imprevistos.
  Decisión: rechazado. Motivo: se mantiene fuera de alcance porque excede el tiempo del MVP y requiere licencias externas.

- Hallazgo 3 (criterio 5): RF-05 (interfaz Streamlit en contenedor separado) podría elevar el esfuerzo de integración en H2 si aparecen conflictos de red entre contenedores.
  Decisión: aplazado. Se valida primero la API en H1 y se acopla Streamlit en H2 usando `API_URL` por variable de entorno.

Acierto: La trazabilidad uno-a-uno entre los requerimientos imprescindibles (RF-01 a RF-04, RNF-01 a RNF-03), los criterios observables (CA-01 a CA-09) y los hitos (H1 a H5) permite verificar cada bloque de forma independiente.
