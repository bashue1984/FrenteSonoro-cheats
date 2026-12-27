"""Build and audit the standalone Windows edition with the upstream data tools."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

NAME = "FrenteSonoro cheats"
VERSION = "1.4.12.1"
SOURCE = "d8859360142e4b501608838c8913c2d2074c92ce"
HERE = Path(__file__).resolve().parent
EXCLUDE = {"musica", "music", "partituras", "config", "temp", "local", "logs", "repeticiones",
           "partidas", "informes_fallo", "servidor", "mapas_usuario", "misiones_usuario", "__pycache__"}
FORBIDDEN = {".env", ".key", ".pem", ".partida", ".log", ".pdb", ".bak", ".tmp", ".mid", ".midi"}
REQUIRED = {"FrenteSonoro cheats.exe", "FrenteSonoroEditor.exe", "LICENSE", "LICENCIA_CONTENIDOS.txt",
            "LICENSES_en.md", "LICENSES_zh.md", "LICENCIAS.md", "python315.dll", "soft_oal.dll",
            "data/datos/clases.fsd", "data/datos/armas.fsd", "data/sonidos/catalogo.fsd",
            "lib/juego/simulacion/trucos_locales.pyc", "lib/juego/simulacion/equipo_local.pyc",
            "lib/juego/simulacion/proteccion_local.pyc", "lib/juego/interfaz/pausa_local.pyc",
            "lib/juego/interfaz/menu_trucos.pyc", "lib/juego/comunidad/guardado.pyc",
            "lib/juego/simulacion/audio_puerto.pyc", "lib/juego/simulacion/equipo_puerto.pyc",
            "lib/juego/simulacion/datos_equipo_pb.pyc", "lib/juego/interfaz/teletransporte_local.pyc"}


def check(ok, why):
    if not ok:
        raise RuntimeError(str(why))


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def inventory(folder):
    files = {}
    for path in sorted(folder.rglob("*")):
        check(not path.is_symlink() and not path.is_junction(), path)
        if not path.is_file():
            continue
        rel = path.relative_to(folder)
        key = rel.as_posix()
        check(not ({"__pycache__", "local", ".git", "musica", "music", "partituras"} & set(rel.parts)), rel)
        check(path.suffix.lower() not in FORBIDDEN and path.name not in {"clave_partidas.bin", ".env"}, rel)
        if rel.parts[0] == "data":
            check(not EXCLUDE.intersection(rel.parts) and path.suffix.lower() != ".json", rel)
        elif path.suffix.lower() in {".mp3", ".ogg", ".wav", ".flac", ".opus"}:
            raise RuntimeError("Unexpected audio outside game data: " + key)
        files[key] = [path.stat().st_size, digest(path)]
    check(not (REQUIRED - files.keys()), REQUIRED - files.keys())
    check(len([key for key in files if key.startswith("data/sonidos/serie/pb_") and key.endswith(".flac")]) == 46,
          "Puerto Bravo effects are missing")
    return files


def run(args, cwd, timeout=600, env=None):
    args = [str(v) for v in args]
    print("Running", args[0], args[1:3], flush=True)
    subprocess.run(args, cwd=cwd, env=env, check=True, timeout=timeout,
                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def copy_data(source, folder, compilar):
    # Use only known source data directories, never an installed game's writable state.
    for area in ("campanas", "datos", "docs", "hrtf", "idiomas", "mapas", "misiones", "mods", "operaciones", "sonidos", "voces"):
        base = source / "data" / area
        check(base.is_dir() and base.resolve() == base, area)
        for item in base.rglob("*"):
            rel = item.relative_to(source)
            if EXCLUDE.intersection(rel.parts) or item.name.startswith("."):
                continue
            check(not item.is_symlink() and not item.is_junction(), rel)
            if not item.is_file():
                continue
            check(item.suffix.lower() not in FORBIDDEN and item.name != "clave_partidas.bin", rel)
            dest = folder / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dest)
    for name in ("mapas_usuario", "misiones_usuario", "config", "logs", "musica"):
        (folder / "data" / name).mkdir(exist_ok=True)
    for name in ("CHANGELOG.md", "LEEME.txt", "README_en.txt", "LEEME_zh.txt"):
        shutil.copy2(source / name, folder / name)
    shutil.copy2(HERE / "README.md", folder / "README.md")
    compilar.proteger_json()
    compilar.comprobar_limpio()


def smoke(folder, out):
    report = out / "smoke.json"
    check(not report.exists(), report)
    env = {**os.environ, "SDL_AUDIODRIVER": "dummy", "SDL_VIDEODRIVER": "dummy",
           "FRENTE_CONFIG": str(out / "unused-config"), "FRENTE_DATA": str(out / "missing-data")}
    run([folder / (NAME + ".exe"), "--check-local", report], out, 200, env)
    data = json.loads(report.read_bytes())
    check(data["ok"] and data["saved_and_resumed"] and len(data["menu"]) == 3
          and data["ticks"] == 100 and data["pb_slots"] == 42 and data["fused"] == 15, data)
    check(not (out / "unused-config").exists() and not (out / "missing-data").exists(),
          "Inherited a foreign directory")
    print(data, flush=True)


def normalize_launchers(folder):
    """Drop the two local source directory names cx_Freeze leaves in launcher tracebacks."""
    import marshal
    from types import CodeType

    def trim(code):
        values = tuple(trim(v) if isinstance(v, CodeType) else v for v in code.co_consts)
        return code.replace(co_filename=Path(code.co_filename).name, co_consts=values)

    library = folder / "lib" / "library.zip"
    clean = library.with_name("library-build.zip")
    # This is the current interpreter's own fresh build, before creating the resource list.
    with zipfile.ZipFile(library) as src, zipfile.ZipFile(clean, "x") as dst:
        for info in src.infolist():
            data = src.read(info)
            if info.filename.startswith("__main__") and info.filename.endswith(".pyc"):
                code = marshal.loads(data[16:])
                data = data[:16] + marshal.dumps(trim(code))
                check(str(Path.home()).encode().lower() not in data.lower(), info.filename)
            dst.writestr(info, data)
    clean.replace(library)


def build(source, out):
    folder = out / NAME
    check(not folder.exists() and not (out / "smoke.json").exists(), "Choose an empty output directory")
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source, text=True).strip()
    check(sha == SOURCE, "Unexpected upstream source revision")
    sys.path.insert(0, str(source))
    from herramientas import compilar
    from juego import VERSION as native
    check(native == "1.4.12", native)
    compilar.SALIDA = folder
    env = {**os.environ, "FRENTE_SOLO_LOCAL": "1", "FRENTE_SALIDA_LOCAL": str(folder),
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"}
    run([sys.executable, "-B", "setup_cx.py", "build_exe"], source, 1200, env)
    check(folder.is_dir() and folder.resolve() == folder, folder)
    # Keep pygame's runtime but omit demos, tests and any sample audio.
    for part in ("examples", "docs", "tests"):
        child = folder / "lib" / "pygame" / part
        if child.is_dir():
            check(child.resolve() == child and child.is_relative_to(folder), child)
            shutil.rmtree(child)
    compilar.arreglar_abi3t()
    run([sys.executable, "-B", "herramientas/poner_numpy_antiguo.py", folder], source, 360, env)
    copy_data(source, folder, compilar)
    normalize_launchers(folder)
    compilar.lista_recursos()
    smoke(folder, out)
    compilar.verificar_lista()
    compilar.comprobar_limpio()
    files = inventory(folder)
    (out / "inventory.json").write_text(json.dumps(files, indent=1), encoding="utf-8")
    print("Verified", len(files), "files")


def archive(out):
    folder = out / NAME
    files = json.loads((out / "inventory.json").read_bytes())
    check(files == inventory(folder), "Staged build changed")
    target = out / ("FrenteSonoro-cheats-" + VERSION + "-windows-x64.zip")
    with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED, compresslevel=4) as z:
        for key in files:
            z.write(folder / key, NAME + "/" + key)
    with zipfile.ZipFile(target) as z:
        check(len(z.infolist()) == len(files), "File count differs")
        for key, expected in files.items():
            with z.open(NAME + "/" + key) as f:
                check(hashlib.file_digest(f, "sha256").hexdigest() == expected[1], key)
    note = dict(version=VERSION, source=SOURCE, name=target.name,
                files=len(files), size=target.stat().st_size, sha256=digest(target),
                inventory_sha256=digest(out / "inventory.json"), smoke=json.loads((out / "smoke.json").read_bytes()))
    (out / "receipt.json").write_text(json.dumps(note, indent=2), encoding="utf-8")
    print("Verified package", note)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path, default=HERE / "source")
    p.add_argument("--output", type=Path, default=HERE / "delivery")
    p.add_argument("--archive-only", action="store_true")
    args = p.parse_args()
    dest = args.output.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    if not args.archive_only:
        build(args.source.resolve(), dest)
    archive(dest)
