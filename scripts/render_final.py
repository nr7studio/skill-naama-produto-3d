# =====================================================================
# Render final (versao 2): 1080x1920, menos samples + denoiser.
# Abre o perfume_3d.blend ja animado (nao reconstroi nem altera a cena).
# Uso (sem abrir a interface):
#   blender.exe -b "perfume_3d.blend" -P render_final.py
# Pode ser interrompido e retomado: pula os frames ja prontos.
# =====================================================================
import bpy, os

BASE = r"C:\Users\Naamã Rodrigues\Documents\perfume 3D"
OUT = os.path.join(BASE, "render_final")
os.makedirs(OUT, exist_ok=True)

sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 300

# GPU (OptiX, ou CUDA se OptiX nao existir)
prefs = bpy.context.preferences.addons['cycles'].preferences
for tipo in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = tipo
        prefs.get_devices()
        if any(d.type == tipo for d in prefs.devices):
            break
    except Exception:
        pass
for d in prefs.devices:
    d.use = d.type != 'CPU'
sc.cycles.device = 'GPU'

# qualidade versao 2
sc.render.engine = 'CYCLES'
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = 100
sc.cycles.samples = 64
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPTIX'
except Exception:
    pass

# saida em frames (retomavel)
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 95
sc.render.filepath = os.path.join(OUT, 'f_')
sc.render.use_overwrite = False
sc.render.use_placeholder = True

bpy.ops.render.render(animation=True)
print('RENDER FINAL PRONTO')
