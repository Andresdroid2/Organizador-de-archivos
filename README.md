# Organizador de archivos

Script en Python que **ordena automáticamente los archivos de una carpeta** según su tipo y su fecha de modificación, y que sigue **vigilando la carpeta en tiempo real** para organizar los archivos nuevos en cuanto aparecen.

## Características

- Selección de la carpeta a ordenar mediante una ventana emergente (`tkinter`)
- Clasificación por tipo de archivo: Imágenes, Excel, DB, PDF, Word y Video
- Subcarpetas por fecha de última modificación (`AAAA-MM`)
- Vigilancia en tiempo real con `watchdog`: los archivos nuevos se mueven solos
- Espera a que el archivo esté libre antes de moverlo (útil con descargas y copias en curso)
- No sobrescribe archivos: si el nombre ya existe, añade la hora al nombre
- Registro de movimientos en `log_movimientos.txt` con fecha, usuario y destino
- Funciona en Windows, Linux y macOS

## Cómo funciona

1. Al ejecutarlo, eliges la carpeta a ordenar.
2. El script crea una carpeta por cada tipo de archivo si no existe.
3. Mueve los archivos que ya están en la carpeta, clasificados por tipo y por mes de modificación.
4. Queda vigilando la carpeta: cada archivo nuevo dispara una nueva organización.
5. Termina al presionar `CTRL+C`.

### Tipos de archivo

| Carpeta    | Extensiones                                                               |
| ---------- | ------------------------------------------------------------------------- |
| `Imagenes` | `.jpg` `.jpeg` `.png` `.gif` `.bmp` `.webp` `.svg` `.tiff` `.ico` `.heic` |
| `Excel`    | `.xlsx` `.xls` `.xlsm` `.xlsb` `.csv` `.ods`                              |
| `DB`       | `.db` `.sqlite` `.sqlite3` `.sql` `.mdb` `.accdb` `.bak`                  |
| `PDF`      | `.pdf`                                                                    |
| `Word`     | `.docx` `.doc` `.docm` `.dotx` `.odt` `.rtf`                              |
| `Video`    | `.mp4` `.avi` `.mkv` `.mov` `.wmv` `.flv` `.webm` `.mpeg` `.m4v`          |

La comparación no distingue mayúsculas: `FOTO.JPG` se trata igual que `foto.jpg`. Los archivos con otras extensiones se quedan donde están.

### Ejemplo de resultado

```
Descargas/
├── Imagenes/
│   ├── 2026-10/
│   │   └── foto.jpg
│   └── 2026-12/
│       └── captura.png
├── PDF/
│   └── 2026-12/
│       └── factura.pdf
├── Excel/
├── DB/
├── Word/
├── Video/
├── notas.txt                 <- tipo no contemplado, no se mueve
└── log_movimientos.txt
```

### Registro de movimientos

Cada archivo movido se anota en `log_movimientos.txt`, dentro de la carpeta elegida:

```
2026-12-08 14:32:10 - Usuario: andres - Movido: factura.pdf -> /ruta/PDF/2026-12/factura.pdf
```

### Archivos repetidos

Si en la carpeta de destino ya existe un archivo con el mismo nombre, el nuevo se guarda con la hora añadida y no se pierde nada:

```
informe.pdf  ->  informe_143210.pdf
```

## Requisitos

- Python 3.8 o superior
- [`watchdog`](https://pypi.org/project/watchdog/)
- `tkinter` (viene con Python en Windows y macOS; en Linux hay que instalarlo)

## Instalación

1. Clona el repositorio:

   ```bash
   git clone https://github.com/<usuario>/<repositorio>.git
   cd <repositorio>
   ```

2. (Opcional) Crea un entorno virtual:

   ```bash
   python -m venv venv
   source venv/bin/activate      # Linux / macOS
   venv\Scripts\activate         # Windows
   ```

3. Instala la dependencia:

   ```bash
   pip install watchdog
   ```

4. En Linux, instala `tkinter` si no lo tienes:

   ```bash
   # Debian / Ubuntu
   sudo apt install python3-tk

   # Fedora
   sudo dnf install python3-tkinter
   ```

## Uso

```bash
python OrganizadorArchivos.py
```

1. Se abre una ventana: elige la carpeta que quieres ordenar.
2. El script organiza lo que ya hay y muestra `Vigilando la carpeta: <ruta>`.
3. Deja la terminal abierta: los archivos nuevos se ordenan solos.
4. Presiona `CTRL+C` para detenerlo.

## Estructura del código

| Elemento                   | Función                                                                                         |
| -------------------------- | ----------------------------------------------------------------------------------------------- |
| `extensiones`              | Diccionario con las carpetas y sus extensiones (tuplas)                                         |
| `archivos(ruta, **kwargs)` | Recorre la carpeta y mueve cada archivo a su destino; recibe el diccionario con `**extensiones` |
| `esperar_archivo(...)`     | Comprueba que el archivo ya no cambia de tamaño y se puede abrir antes de moverlo               |
| `ManejarEventos`           | Manejador de `watchdog`; al crearse un archivo vuelve a ejecutar `archivos`                     |
| `Observer`                 | Vigila la carpeta elegida (sin entrar en subcarpetas)                                           |

## Personalización

Para añadir un tipo de archivo o una extensión, edita el diccionario `extensiones`:

```python
extensiones = {
    "Imagenes": (".jpg", ".png"),
    "Audio": (".mp3", ".wav", ".flac"),
}
```

Usa siempre **tuplas** (si solo hay un elemento, con coma final: `(".pdf",)`) y extensiones en **minúsculas**.

## Solución de problemas

- **`ModuleNotFoundError: No module named 'watchdog'`:** ejecuta `pip install watchdog`.
- **`ModuleNotFoundError: No module named 'tkinter'` (Linux):** instala `python3-tk` con los comandos de arriba.
- **`No se pudo acceder a <archivo> porque está siendo utilizado`:** el archivo seguía abierto o descargándose. Se intentará de nuevo la próxima vez que se organice la carpeta.
- **No aparece la ventana de selección:** en servidores o sesiones sin entorno gráfico `tkinter` no puede abrirla.

## Limitaciones

- Solo trabaja con la carpeta elegida, no con sus subcarpetas (`recursive = False`).
- Cada archivo nuevo dispara una revisión de toda la carpeta, así que los archivos pendientes se mueven en ese momento.
- Los archivos que terminan de descargarse renombrando un temporal (por ejemplo `.crdownload`) pueden quedarse sin mover hasta que llegue otro archivo nuevo, porque el script solo reacciona a la creación de archivos.
- Los archivos con extensiones no incluidas en `extensiones` no se mueven.
- Los movimientos no se pueden deshacer automáticamente; el log sirve para saber dónde quedó cada archivo.

## Licencia

Este proyecto está bajo la licencia MIT. Consulta el archivo `LICENSE` para más detalles.
