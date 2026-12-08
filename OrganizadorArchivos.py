import os
import shutil
from tkinter import Tk,filedialog
from datetime import datetime
import getpass
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time

user = getpass.getuser()

ventana = Tk()
ventana.withdraw()

class ManejarEventos(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            print(f"Nuevo archivo detectado: {event.src_path}")
            archivos(ruta,**extensiones)

#Ruta para ordenar archivos
ruta = filedialog.askdirectory(title="Seleccione la carpeta a ordenar")

if not ruta:
    print("No se seleccionó ninguna carpeta")
    raise SystemExit

#Crear las carpetas si no existe
extensiones={
    "Imagenes": (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg", ".tiff", ".ico", ".heic"),
    "Excel": (".xlsx", ".xls", ".xlsm", ".xlsb", ".csv", ".ods"),
    "DB": (".db", ".sqlite", ".sqlite3", ".sql", ".mdb", ".accdb", ".bak"),
    "PDF": (".pdf",),
    "Word": (".docx", ".doc", ".docm", ".dotx", ".odt", ".rtf"),
    "Video": (".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".mpeg", ".m4v"),
}
def esperar_archivo(ruta_archivo, intentos=10, espera=0.5):
    tamano_anterior = -1
    for _ in range(intentos):
        try:
            tamano = os.path.getsize(ruta_archivo)
            if tamano == tamano_anterior:
                with open(ruta_archivo, "rb"):
                    return True
            tamano_anterior = tamano
        except OSError:
            pass
        time.sleep(espera)
    return False

def archivos (ruta,**kwargs):
    usuario = getpass.getuser()
    log_path = os.path.join(ruta, "log_movimientos.txt")
    for carpeta, extension in kwargs.items():
        carpeta_tipo = os.path.join(ruta,carpeta)
        for archivo in os.listdir(ruta):
            origen = os.path.join(ruta, archivo)
            if os.path.isfile(origen) and archivo.lower().endswith(extension) and archivo != "log_movimientos.txt":
                    if not esperar_archivo(origen):
                        print(f"No se pudo acceder a {archivo} porque está siendo utilizado")
                        continue
                    #Obtener fecha de ultima modificación
                    fecha_mod= datetime.fromtimestamp(os.path.getmtime(origen))
                    subcarpeta_fecha = fecha_mod.strftime("%Y-%m")
                    #Crear subcarpetas
                    carpeta_fecha = os.path.join(carpeta_tipo,subcarpeta_fecha)
                    if not os.path.exists(carpeta_fecha):
                        os.makedirs(carpeta_fecha)
                    #Mueve a la subcarpeta
                    destino = os.path.join(carpeta_fecha,archivo)
                    #Evita sobre escrinbir un archivo
                    if os.path.exists(destino):
                        nombre, ext = os.path.splitext(archivo)
                        destino = os.path.join(
                            carpeta_fecha,
                            f"{nombre}_{datetime.now().strftime('%H%M%S')}{ext}"
                        )
                    #Mueve el archivo a la carpeta
                    shutil.move(origen, destino)
                    #Logs
                    with open(log_path, "a", encoding="utf-8") as log:
                        log.write(
                            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - "
                            f"Usuario: {usuario} - Movido: {archivo} -> {destino}\n"
                        )

#Creación de carpetas
for carpeta in extensiones.keys():
    ruta_carpeta = os.path.join(ruta,carpeta)

    if not os.path.exists(ruta_carpeta):
        os.makedirs(ruta_carpeta)

#Mover los archivos a la carpeta creada
archivos(ruta,**extensiones)

#Observador
manejador_eventos =  ManejarEventos()
observador = Observer()
observador.schedule(manejador_eventos,ruta,recursive = False)
observador.start()

print(f"Vigilando la carpeta: {ruta}")
print("Presiona CTRL+C para detener el programa")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Deteniendo el programa")
finally:
    observador.stop()
    observador.join()