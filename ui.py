import subprocess
import tempfile
import os


def _run(args):
    return subprocess.run(args, capture_output=True, text=True)


def _clean(out):
    out = out.strip()
    if out.endswith("|"):
        out = out[:-1]
    return out.strip()


def list_menu(title, text, options, width=450, height=300):
    args = [
        "yad", "--list", "--title", title, "--center", "--text", text,
        "--column", "Opción",
    ]
    args += options
    args += [
        "--width", str(width), "--height", str(height),
        "--no-headers", "--print-column=1",
        "--button=Seleccionar!gtk-ok:0",
    ]
    res = _run(args)
    if res.returncode != 0:
        return None
    out = _clean(res.stdout)
    if not out:
        return None
    return out.split("|")[0].strip()


def form(title, text, fields, width=400, height=250):
    n = len(fields)
    args = ["yad", "--form", "--title", title, "--center", "--text", text]
    for f in fields:
        args.append(f"--field={f}")
    args += [
        "--width", str(width), "--height", str(height),
        "--button=Guardar!gtk-save:0",
        "--separator=|",
    ]
    res = _run(args)
    if res.returncode != 0:
        return None

    out = res.stdout
    if out.endswith("\n"):
        out = out[:-1]
    if out.endswith("|"):
        out = out[:-1]
    parts = out.split("|")

    if len(parts) < n:
        parts += [""] * (n - len(parts))
    elif len(parts) > n:
        parts = parts[:n]
    return parts


def entry(title, text, hide=False, width=350):
    args = [
        "yad", "--entry", "--title", title, "--text", text,
        "--center", "--width", str(width),
    ]
    if hide:
        args.append("--hide-text")
    res = _run(args)
    if res.returncode != 0:
        return None
    return _clean(res.stdout).strip()


def info(text, title="Información"):
    _run([
        "yad", "--info", "--title", title, "--text", text,
        "--center", "--button=Ok!gtk-ok:0",
    ])


def error(text, title="Error"):
    _run([
        "yad", "--error", "--title", title, "--text", text,
        "--center",
    ])


def question(text, title="Confirmar"):
    res = _run([
        "yad", "--question", "--title", title, "--text", text,
        "--center",
    ])
    return res.returncode == 0


def text_info(title, content, width=750, height=400):
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt", encoding="utf-8") as f:
        f.write(content)
        path = f.name
    try:
        _run([
            "yad", "--text-info", "--title", title, "--filename", path,
            "--width", str(width), "--height", str(height),
            "--center", "--button=Volver!gtk-ok:0",
        ])
    finally:
        os.unlink(path)


def checklist(title, text, rows, width=600, height=400):
    args = [
        "yad", "--list", "--checklist", "--title", title, "--center",
        "--text", text,
        "--column=ID", "--column=Nombre", "--column=Asistió",
    ]
    for id_socio, nombre, estado in rows:
        args += [str(id_socio), nombre, "TRUE" if estado else "FALSE"]
    args += [
        "--width", str(width), "--height", str(height),
        "--button=Guardar!gtk-ok:0",
        "--print-column=1",
    ]
    res = _run(args)
    if res.returncode != 0:
        return None
    out = _clean(res.stdout)
    if not out:
        return []
    ids = []
    for linea in out.splitlines():
        linea = linea.strip()
        if not linea:
            continue
        first = linea.split("|")[0].strip()
        if first.isdigit():
            ids.append(int(first))
    return ids