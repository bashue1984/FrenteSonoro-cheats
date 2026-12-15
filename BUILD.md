# Rebuild from the published source

Use a fresh Windows x64 checkout of [Frente Sonoro 1.4.10](https://github.com/hxebolax/FrenteSonoro/tree/e79008abfd3ffce2ee8e94fdd0313f70f36cca74), Git and CPython 3.15. The required launcher, game code, menu changes and test cases are all in offline.patch. Keep this repository outside the original game installation.

Run the following in PowerShell from this repository. Use an empty destination for the source checkout. Check the exit code at each step. Stop if the checkout or patch check fails.

```powershell
git clone --branch v1.4.10 --single-branch --depth 1 https://github.com/hxebolax/FrenteSonoro.git source
if ($LASTEXITCODE -ne 0) { throw "Clone failed" }
if ((git -C source rev-parse HEAD) -ne "e79008abfd3ffce2ee8e94fdd0313f70f36cca74") { throw "Wrong source version" }
git -C source apply --check ../offline.patch
if ($LASTEXITCODE -ne 0) { throw "Patch mismatch" }
git -C source apply ../offline.patch
if ($LASTEXITCODE -ne 0) { throw "Patch failed" }
py -3.15 -m venv venv
$python = (Resolve-Path -LiteralPath .\venv\Scripts\python.exe).Path
& $python -m pip install -r source\requirements-dev.txt
if ($LASTEXITCODE -ne 0) { throw "Dependencies failed" }
Push-Location -LiteralPath source
try {
    & $python -B -m pytest -q -p no:cacheprovider pruebas
    if ($LASTEXITCODE -ne 0) { throw "Tests failed" }
    $env:FRENTE_SOLO_LOCAL = "1"
    & $python -B setup_cx.py build_exe
    if ($LASTEXITCODE -ne 0) { throw "Compilation failed" }
} finally {
    Remove-Item -LiteralPath Env:\FRENTE_SOLO_LOCAL -ErrorAction SilentlyContinue
    Pop-Location
}
& $python -B package_addon.py
```

The package script expects a clean build directory. It writes a new ZIP, checks the extracted bytes and omits caches, local settings and pygame demo files. No base game data is included.

For a silent check of the compiled launcher, pass `--check-local` followed by the absolute path to the original 1.4.10 installation and the path of a new JSON report outside that installation. The checker uses a temporary configuration and the game's test audio and video drivers. The report covers the localized menus, a simulated local match, inventory and protection scope. A zero exit code means those checks passed.
