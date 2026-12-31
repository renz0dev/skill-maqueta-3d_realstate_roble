# Producción reproducible

## Preparación

Usa Python con NumPy, Pillow y ModernGL, Blender 4.3.2 o compatible, OpenGL 3.3, FFmpeg, Node.js y npm. Para el montaje final se usa Remotion y un transcriptor por palabra como Whisper. Los ejecutables se instalan aparte. FFMPEG puede contener la ruta completa del ejecutable. No ejecutes las plantillas dentro de la habilidad.

Ejecuta python scripts/iniciar.py RUTA_NUEVA desde la raíz de la habilidad. Entra en esa carpeta para los demás pasos. El inicializador copia el ejemplo a un directorio nuevo y rechaza sobrescribir proyectos. Conserva la licencia de la fuente.

## Maqueta y cámara

1. Elige animación limpia sin rótulos añadidos, insertos, voz ni efectos, o montaje final con voz y subtítulos. Usa la voz entregada y conserva el proyecto editable. Sin música por defecto. Consulta P44 solo para estilo final.
2. En work, main.py y detail.py generan el decorado. buildcity.py deriva site.py. Usa [geometría](geometria.md) para el predio. Conserva los puntos de inserción de export3.py, buildcity.py y urban.py al editar funciones.
3. Separa la maqueta vacía y la ocupación futura. Revisa frentes hacia las calles y una casa por celda en la proyección.
4. Ejecuta desde la carpeta nueva, en orden.

    blender -b -t 6 -P work/atlas.py -- 0
    blender -b -t 6 -P work/buildcity.py -- 0
    python work/cinema.py test 7 10 14 19 23.5 25.5 32 37 41 44 48 50.5 53 55.5 58 60 63 69 74 84

Aplica [validación](validacion.md) antes de ejecutar `python work/cinema.py`. Para una prueba parcial elige únicamente los segundos afectados.

Verifica los cuatro archivos full0 a full3 y city0 y city1 de extensión npz. Inspecciona cine*.png antes del render completo. El video limpio queda en output/El-Roble-Vuelo-Residencial.mp4. Renómbralo según el proyecto.

5. cinema.py define cámara y montaje, visual4.py aporta iluminación y sombreadores. La base de 87 s reparte el tiempo entre ruta 0–22, acceso y vuelo 22–39, armado del pórtico 39–51 y urbanización 51–87. Mantén una panorámica de unos siete segundos sobre todo el terreno antes de construir. Sigue el vehículo, abre a vista aérea, muestra el horizonte, monta el acceso por piezas, abre las puertas y revela las viviendas. Alterna vista de calle, vuelo oblicuo, órbita del parque y vista general final. Ajusta también índices, intervalos de materiales y muestras de animación si cambias el orden.

## Voz y edición

Alinea las frases con sus planos. Exporta output/Edicion/public/voz.wav mono 48 kHz con pausas, desde el segundo cero. Copia la animación a public/base.mp4 y la voz limpia a public/mix.wav dentro de Edicion. Mezcla solo al final para evitar efectos duplicados.

Reemplaza props.json con la transcripción de la voz editada, en milisegundos absolutos. Forma páginas de una a cuatro palabras, dos líneas como máximo. Ejemplo de estructura:

    {"pages":[[{"text":"Tu","startMs":120,"endMs":270},{"text":"terreno","startMs":270,"endMs":720}]]}

Revisa topónimos y cifras escuchando la grabación. No dividas uniformemente el tiempo de una frase. Si está disponible caption-animation, úsala con el componente suministrado. En index.tsx reasigna icons, hero y saltos de línea a los índices nuevos. Mantén Montserrat 900, borde oscuro, palabra activa amarilla, subrayado verde y entrada con resorte. Centra dentro del 80 % del ancho, a un 65 % de altura. Evita tapar el hito principal. Ajusta durationInFrames a duración base por 30 y el límite final de 88000 ms para videos más largos.

Desde output/Edicion ejecuta npm ci y comprueba los fotogramas con npx remotion still index.tsx Captions prueba.png --frame=28 --props=props.json. Repite con nombres distintos para mitad, última palabra y precio. Exporta con npx remotion render index.tsx Captions ../ConCaptions.mp4 --props=props.json --concurrency=4 --crf=16 --audio-bitrate=192k --jpeg-quality=94.

## Corte sin música

Edita work/ritmo.json. Los tiempos de muestra pertenecen únicamente al caso El Roble. Usa seconds para la duración de la base. Sustituye cuts por las pausas reales en orden, cada una como [inicio en segundos, fin en segundos, fotogramas que quedan]. Detecta silencio de voz con ffmpeg -i output/Edicion/public/voz.wav -af silencedetect=n=-40dB:d=0.54 -f null -. Conserva margen a ambos lados y evita acelerar planos imprescindibles. Prueba 9–19 fotogramas por transición y hasta 25 para un cambio amplio. Si hay voz en el corte, corrige el intervalo. Usa air para barridos, pop para acentos y hit para golpes graves, en segundos de la base. Los cortes ya reciben barrido propio. El ejemplo usa 11 cortes que ahorran 12,2 s.

Desde la carpeta nueva ejecuta python work/maqueta-3d/scripts/finalizar.py. Procesa una base 1080 × 1920 a 30 fps con rango completo y voz independiente. Crea output/Final.mp4 y output/Final.srt sobre la misma correspondencia de fotogramas. Comprueba duración, imagen, voz, precio y cierre, y revisa que no haya música ni palabras solapadas. Conserva originales y proyecto de edición por separado.
