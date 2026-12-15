"""Make a separate Windows add-on without game content or personal state."""
from pathlib import Path
import hashlib
import zipfile

HERE = Path(__file__).resolve().parent
BASE = HERE / "source" / "dist" / "FrenteSonoro cheats"
OUTPUT = HERE / "FrenteSonoro-cheats-1.4.10.1-windows-x64.zip"
REQUIRED = {"FrenteSonoro cheats.exe", "LICENSE", "LICENCIAS.md", "LICENSES_en.md",
            "LICENSES_zh.md", "LICENCIA_CONTENIDOS.txt", "python315.dll", "soft_oal.dll",
            "lib/juego/simulacion/trucos_locales.pyc", "lib/juego/interfaz/pausa_local.pyc",
            "lib/juego/interfaz/menu_trucos.pyc", "lib/juego/simulacion/proteccion_local.pyc",
            "lib/juego/simulacion/equipo_local.pyc"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build():
    files = {}
    for path in sorted(BASE.rglob("*")):
        if path.is_symlink() or path.is_junction() or not path.resolve().is_relative_to(BASE.resolve()):
            raise ValueError("Unexpected path: " + str(path))
        if not path.is_file():
            continue
        rel = path.relative_to(BASE)
        if ("__pycache__" in rel.parts or "tests" in rel.parts
                or rel.parts[:3] in (("lib", "pygame", "examples"), ("lib", "pygame", "docs"))):
            continue
        if rel.parts[0] in ("data", "local", "config") or path.suffix.lower() in {
                ".log", ".zip", ".fsd", ".ogg", ".wav", ".mp3", ".env", ".pdb", ".key", ".pem"}:
            if rel.as_posix() != "lib/library.zip":
                raise ValueError("Unreviewed build input: " + str(rel))
        files[rel.as_posix()] = path
    if REQUIRED - files.keys():
        raise ValueError(sorted(REQUIRED - files.keys()))
    files["README.md"] = HERE / "README.md"
    hashes = {}
    with zipfile.ZipFile(OUTPUT, "x", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for key, src in sorted(files.items()):
            name = BASE.name + "/" + key
            data = src.read_bytes()
            hashes[name] = digest(data)
            archive.writestr(name, data)
    with zipfile.ZipFile(OUTPUT) as archive:
        if len(archive.infolist()) != len(hashes) or set(archive.namelist()) != set(hashes):
            raise ValueError("ZIP inventory mismatch")
        for name, expected in hashes.items():
            if digest(archive.read(name)) != expected:
                raise ValueError(name)
    print(len(hashes), OUTPUT.stat().st_size, digest(OUTPUT.read_bytes()))


if __name__ == "__main__":
    build()
