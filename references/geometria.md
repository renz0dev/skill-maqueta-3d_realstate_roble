# Planta reproducible · pp. 29–31
Ejecuta `python scripts/geometria.py` desde la skill. Con `--csv nuevo.csv --cenital planta.png` entrega la tabla recalculada y un dibujo de control en rutas nuevas. Para una consulta puntual filtra [lotes.csv](../data/lotes.csv) por id_visual o manzana. Es el adjunto intacto. A01, J12 y demás son claves internas, sin equivalencia registral.

[geometria.json](../data/geometria.json) contiene las 20 subdivisiones, cuatro rectángulos de contorno, parque y recuentos. U y V son unidades del dibujo. Divide cada bloque por columnas y filas desde su esquina inferior izquierda, recorriendo filas dentro de cada columna. Resta origen_u a U y multiplica ambos ejes por la raíz de área objetivo entre área del dibujo. Así se conserva la precisión de la v2 frente al factor redondeado de P31. X crece a la derecha, Y hacia el fondo y Z arriba. Origen en el acceso entre A y B.

Las 4 ha son el objetivo escénico. Los 40 025,91 m² citados en p. 29 pertenecen al ejemplo contractual. La suma de lotes excluye espacios comunes. Conserva el cuello, ambos brazos desiguales y el parque sobre F junto a E. Los colores de P29 carecen de leyenda comprobada.

La copia inicializada usa work/geometria.json en parcel.py y urban.py. Los bordes exteriores, letreros y objetos de decorado son específicos de esta maqueta. Si rediseñas el contorno, revísalos por separado. Los controles rechazan solapes, salidas del perímetro, recuentos incorrectos y diferencias superiores al redondeo del CSV. Revisa P30 para validar distribución y P31 para auditar la tabla.
