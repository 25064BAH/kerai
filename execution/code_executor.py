"""Vérifie puis exécute un programme avec les compilateurs installés sur ce PC (sans bac à sable)."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SQL = "import sqlite3,sys\ndb=sqlite3.connect(':memory:')\nbuf=''\nfor line in open('main.sql',encoding='utf-8'):\n buf+=line\n if sqlite3.complete_statement(buf):\n  for r in db.execute(buf): print(*r,sep=' | ')\n  buf=''\nif buf.strip(): sys.exit('SQL : point-virgule manquant ?')"
PY_CHECK = "compile(open('main.py',encoding='utf-8').read(),'main.py','exec')"
# langage : (fichier, commande de vérification, commande d'exécution)
LANGS = {
    "python": ("main.py", [sys.executable, "-c", PY_CHECK], [sys.executable, "main.py"]),
    "javascript": ("main.js", ["node", "--check", "main.js"], ["node", "main.js"]),
    "c": ("main.c", ["gcc", "-fsyntax-only", "main.c"], ["gcc", "main.c", "-o", "prog.exe", "-lm"]),
    "cpp": ("main.cpp", ["g++", "-fsyntax-only", "main.cpp"], ["g++", "main.cpp", "-o", "prog.exe"]),
    "java": ("Main.java", ["javac", "-encoding", "utf-8", "{file}"], ["java", "{cls}"]),
    "php": ("main.php", ["php", "-l", "main.php"], ["php", "main.php"]),
    "ruby": ("main.rb", ["ruby", "-c", "main.rb"], ["ruby", "main.rb"]),
    "go": ("main.go", ["go", "vet", "main.go"], ["go", "build", "-o", "prog.exe", "main.go"]),
    "rust": ("main.rs", ["rustc", "--emit=metadata", "main.rs"], ["rustc", "main.rs", "-o", "prog.exe"]),
    "bash": ("main.sh", ["bash", "-n", "main.sh"], ["bash", "main.sh"]),
    "sql": ("main.sql", None, [sys.executable, "-c", SQL]),
}


def _call(cmd, folder, stdin=""):
    name = (os.getenv("BASH_PATH") or cmd[0]) if cmd[0] == "bash" else cmd[0]
    exe = name if os.path.isabs(name) else shutil.which(name)
    if not exe:
        return 1, f"« {cmd[0]} » est introuvable : installez-le ou ajoutez-le au PATH."
    env = {k: v for k, v in os.environ.items() if not re.search("KEY|TOKEN|SECRET|PASSWORD", k)}
    log = folder / "out.log"
    with open(log, "wb") as out:
        try:
            code = subprocess.run([exe, *cmd[1:]], cwd=folder, env=env, input=stdin.encode(),
                                  stdout=out, stderr=subprocess.STDOUT, timeout=15).returncode
        except subprocess.TimeoutExpired:
            code, _ = 1, out.write("\nArrêté : plus de 15 secondes.".encode())
    with open(log, "rb") as f:
        return code, f.read(20000).decode("utf-8", errors="replace")


def execute(lang: str, source: str, stdin: str = "", check_only: bool = False) -> dict:
    name, check, run = LANGS[lang]
    cls = "Main"
    if lang == "java":
        found = re.search(r"public\s+(?:final\s+)?class\s+(\w+)", source) or re.search(r"class\s+(\w+)", source)
        cls = found.group(1) if found else "Main"
        name = f"{cls}.java"
    fill = lambda cmd: [a.replace("{file}", name).replace("{cls}", cls) for a in cmd]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        folder = Path(tmp)
        (folder / name).write_text(source, encoding="utf-8", newline="\n")
        if check:
            code, output = _call(fill(check), folder)
            if code or check_only:
                return {"ok": not code, "output": output}
        elif check_only:
            return {"ok": True, "output": ""}
        if lang in ("c", "cpp", "go", "rust"):
            code, output = _call(run, folder)
            if code:
                return {"ok": False, "output": output}
            run = [str(folder / "prog.exe")]
        code, output = _call(fill(run), folder, stdin)
        return {"ok": not code, "output": output}
