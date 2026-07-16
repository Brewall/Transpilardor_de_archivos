% Hechos de compatibilidad nativa
compatible_directo(texto).
compatible_directo(titulo).

% Regla de inferencia para resolución de conflictos
evaluar_nodo(Tipo, Accion) :- compatible_directo(Tipo), Accion = 'procesar_directo'.
evaluar_nodo(Tipo, Accion) :- \+ compatible_directo(Tipo), Accion = 'aplanar_estructura'.
