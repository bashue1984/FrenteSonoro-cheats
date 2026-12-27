# Rebuild the standalone Windows edition

The source is the exact [Frente Sonoro v1.4.12 revision](https://github.com/hxebolax/FrenteSonoro/tree/d8859360142e4b501608838c8913c2d2074c92ce) plus **offline.patch**. The binary patch includes the adapted Puerto Bravo effects. Building requires 64-bit CPython 3.15, Git, a writable workspace outside either installed game, and an empty output location. The release was built with CPython 3.15.3.

Run the following in PowerShell from this repository. Stop if any command fails. The sparse checkout keeps the optional music and sheet music out of the build.

```powershell
git clone --branch v1.4.12 --single-branch --depth 1 --filter=blob:none --no-checkout https://github.com/hxebolax/FrenteSonoro.git source
git -C source sparse-checkout set --no-cone '/*' '!/data/musica/' '!/data/partituras/' '!/data/mods/*/musica/'
git -C source checkout --detach v1.4.12
if ((git -C source rev-parse HEAD) -ne 'd8859360142e4b501608838c8913c2d2074c92ce') { throw 'Wrong revision' }
git -C source apply --check ../offline.patch
git -C source apply ../offline.patch
py -3.15 -m venv venv
& .\venv\Scripts\python.exe -m pip install -r source\requirements-dev.txt
```

## Check the local rules

```powershell
$env:PYTHONUTF8 = '1'
$env:SDL_AUDIODRIVER = 'dummy'
$env:SDL_VIDEODRIVER = 'dummy'
$env:FRENTE_IDIOMA = 'es'
Push-Location source
& ..\venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider pruebas/test_fusion_prendas.py pruebas/test_1412_guardar_y_trucos.py pruebas/test_pausa_local.py pruebas/test_menu_trucos.py pruebas/test_permanencia_local.py pruebas/test_proteccion_local.py pruebas/test_equipo_local.py pruebas/test_salto_local.py pruebas/test_guardado_comunidad.py pruebas/test_audio_puerto.py pruebas/test_equipo_puerto.py
Pop-Location
```

## Build and verify

```powershell
& .\venv\Scripts\python.exe -B package_addon.py
```

The builder uses the native cx_Freeze definition and data tools. It packages the game, editor, sound effects, maps, missions, languages, manuals and licences. A hidden test of the frozen executable uses temporary settings and save data. It verifies English, Spanish and Chinese menus, a local match, a save and resume, all 42 Puerto Bravo weapon slots and the permanent protection of all 15 wearable items. No live player profiles, game keys, credentials or soundtrack files are required.

The resulting portable ZIP, inventory, smoke report and receipt appear under **delivery**. The builder checks every file in the archive against the staged SHA-256 inventory. Only the ZIP belongs on the release page. Test settings and diagnostic reports should stay local. Use the optional `--source` and `--output` arguments for a different source checkout or empty output directory. Build again from the pinned revision when changing the code. The original game can remain installed separately.
