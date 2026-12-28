# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Ligação ao JavaFoil instalado no computador: procura, processo sem janela e leitura dos resultados.

O JavaFoil não vem com esta aplicação. As classes são usadas na pasta onde o utilizador o instalou, sem alterações,
e as preferências dele não são lidas nem escritas (ver java/FoilHost.java).
"""
import glob
import math
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass

import numpy as np

from .engine import NO_WINDOW, Cancelled, XfoilError, _floats
from .flow import rotate
from .idioma import _t

JAVA_MIN, JAVA_JS, JAVA_MAX = 8, 14, 25     # o motor de JavaScript saiu do Java 15; a java.applet saiu do Java 26
URL_JAVAFOIL = "https://www.mh-aerotools.de/airfoils/javafoil.htm"
URL_JAVA = "https://adoptium.net/temurin/releases/?version=8"


class JavaFoilError(XfoilError):
    pass


# --------------------------------------------------------------------------
# Procura no computador
# --------------------------------------------------------------------------

def _roots():
    seen = []
    for v in ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432", "LOCALAPPDATA"):
        p = os.environ.get(v)
        if p and p not in seen:
            seen.append(p)
    return seen


def jar_dir(path):
    """Pasta com o javafoil.jar, a partir da pasta (ou ficheiro) indicada."""
    if not path:
        return None
    if os.path.isfile(path):
        path = os.path.dirname(path)
    for p in (path, os.path.join(path, "java"), os.path.join(path, "JavaFoil", "java"), os.path.join(path, "JavaFoil")):
        if all(os.path.isfile(os.path.join(p, j)) for j in ("javafoil.jar", "mhclasses.jar")):
            return os.path.normpath(p)
    return None


def _registry_dirs():
    try:
        import winreg as w
    except ImportError:
        return
    for hive in (w.HKEY_LOCAL_MACHINE, w.HKEY_CURRENT_USER):
        for view in (w.KEY_WOW64_64KEY, w.KEY_WOW64_32KEY):
            try:
                k = w.OpenKey(hive, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", 0, w.KEY_READ | view)
            except OSError:
                continue
            for i in range(w.QueryInfoKey(k)[0]):
                try:
                    s = w.OpenKey(k, w.EnumKey(k, i))
                    if "javafoil" not in str(w.QueryValueEx(s, "DisplayName")[0]).lower():
                        continue
                except OSError:
                    continue
                for n in ("InstallLocation", "UninstallString", "DisplayIcon"):
                    try:
                        v = str(w.QueryValueEx(s, n)[0]).strip().strip('"')
                    except OSError:
                        continue
                    if v:
                        yield v if os.path.isdir(v) else os.path.dirname(v.split('"')[0])


def _shortcut_dirs():
    pats = []
    for v, sub in (("APPDATA", r"Microsoft\Windows\Start Menu\Programs"), ("ProgramData", r"Microsoft\Windows\Start Menu\Programs"),
                   ("USERPROFILE", "Desktop"), ("PUBLIC", "Desktop")):
        if os.environ.get(v):
            b = os.path.join(os.environ[v], sub)
            pats += [os.path.join(b, "*JavaFoil*.lnk"), os.path.join(b, "*", "*JavaFoil*.lnk"), os.path.join(b, "*", "*", "*JavaFoil*.lnk")]
    for pat in pats:
        for f in glob.glob(pat):
            try:
                raw = open(f, "rb").read()
            except OSError:
                continue
            for txt in (raw.decode("latin-1"), raw.decode("utf-16-le", "ignore"), raw[1:].decode("utf-16-le", "ignore")):
                for m in re.findall(r'[A-Za-z]:\\[^\x00-\x1f"<>|?*]+', txt):
                    yield m if os.path.isdir(m) else os.path.dirname(m)


def find_javafoil(manual=""):
    d = jar_dir(manual)
    if d:
        return d
    for r in _roots():
        for s in (r"MH AeroTools\JavaFoil", "JavaFoil", r"Programs\MH AeroTools\JavaFoil"):
            d = jar_dir(os.path.join(r, s))
            if d:
                return d
    for src in (_registry_dirs, _shortcut_dirs):
        for p in src():
            for q in (p, os.path.dirname(p)):
                d = jar_dir(q)
                if d:
                    return d
    return None


def java_version(exe):
    """Número principal da versão (8, 11, 21…) ou None."""
    rel = os.path.join(os.path.dirname(os.path.dirname(exe)), "release")
    txt = ""
    if os.path.isfile(rel):
        txt = open(rel, encoding="utf-8", errors="replace").read()
    m = re.search(r'JAVA_VERSION="([\d._]+)', txt)
    if not m:
        try:
            r = subprocess.run([exe, "-version"], capture_output=True, timeout=15, creationflags=NO_WINDOW)
        except (OSError, subprocess.TimeoutExpired):
            return None
        m = re.search(r'version "([\d._]+)', (r.stderr + r.stdout).decode("latin-1"))
    if not m:
        return None
    p = re.split(r"[._]", m.group(1))
    return int(p[1]) if p[0] == "1" and len(p) > 1 else int(p[0])


def _java_candidates():
    if os.environ.get("JAVA_HOME"):
        yield os.path.join(os.environ["JAVA_HOME"], "bin", "java.exe")
    for r in _roots():
        for s in (r"Java\*", r"Eclipse Adoptium\*", r"Eclipse Foundation\*", r"AdoptOpenJDK\*", r"Microsoft\jdk*", r"Zulu\*",
                  r"Amazon Corretto\*", r"BellSoft\*", r"Semeru\*", r"Programs\Eclipse Adoptium\*"):
            for b in glob.glob(os.path.join(r, s)):
                for e in (r"bin\java.exe", r"jre\bin\java.exe"):
                    yield os.path.join(b, e)
    p = shutil.which("java")
    if p:
        yield p


def find_java(manual=""):
    """(java.exe, versão) mais adequado, ou (None, lista das versões que não servem)."""
    if manual and os.path.isdir(manual):
        manual = next((q for q in (os.path.join(manual, "java.exe"), os.path.join(manual, "bin", "java.exe")) if os.path.isfile(q)), "")
    if manual and os.path.isfile(manual):
        return manual, java_version(manual)
    ok, bad, seen = [], [], set()
    for e in _java_candidates():
        k = os.path.normcase(os.path.realpath(e))
        if k in seen or not os.path.isfile(e):
            continue
        seen.add(k)
        v = java_version(e)
        if v is None:
            continue
        if JAVA_MIN <= v <= JAVA_MAX:
            ok.append((v > JAVA_JS, v, e))
        else:
            bad.append(v)
    if ok:
        _, v, e = min(ok)
        return e, v
    return None, sorted(set(bad))


def host_dir():
    base = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "java")


# --------------------------------------------------------------------------
# Tipos de dados
# --------------------------------------------------------------------------

STALL = ["CalcFoil", "Eppler", _t("Sem correção")]
TRANSITION = [_t("Eppler padrão"), _t("Eppler alargado"), "Michel 1", "Michel 2", "H12-Re(s)", "Granville",
              _t("Drela eⁿ (XFOIL até 1991)"), _t("Drela eⁿ (XFOIL depois de 1991)"), "Arnal (Würz)"]
ROUGH = [_t("Lisa"), _t("Tecido pintado"), _t("Rugosidade padrão NACA"), _t("Suja, com insetos")]


@dataclass
class JfOptions:
    stall: int = 0
    transition: int = 0
    rough: int = 0
    aspect: int = 0             # 0 = asa infinita
    sweep: float = 0.0
    surface: int = 0            # 0 livre, 1 solo, 2 superfície de água
    hos: float = 1.0            # altura / envergadura
    pivot: tuple = (0.25, 0.0)
    density: float = 1.225


@dataclass
class Element:
    name: str
    xy: np.ndarray


def write_elements(path, els):
    with open(path, "w", encoding="ascii", errors="replace") as f:
        f.write(" + ".join(e.name for e in els)[:70] + "\n")
        for i, e in enumerate(els):
            if i:
                f.write("9999.9\t9999.9\n")
            f.writelines(f"{x:.8f}\t{y:.8f}\n" for x, y in e.xy)


def read_elements(text, fallback=_t("Perfil")):
    """Coordenadas de um ou vários elementos: separados por uma linha com x e y >= 999, como no JavaFoil."""
    name, blocks, cur = fallback, [], []
    lines = [l.strip() for l in text.replace("\r", "\n").split("\n") if l.strip()]
    if lines and (len(_floats(lines[0]) or []) < 2):
        name, lines = lines[0], lines[1:]
    for l in lines:
        v = _floats(l)
        if not v or len(v) < 2:
            continue
        if abs(v[0]) >= 999 or abs(v[1]) >= 999:
            if len(cur) > 4:
                blocks.append(np.array(cur))
            cur = []
        else:
            cur.append(v[:2])
    if len(cur) > 4:
        blocks.append(np.array(cur))
    if not blocks:
        raise ValueError(_t("Não encontrei coordenadas neste ficheiro."))
    return name, blocks


# --------------------------------------------------------------------------
# Motor
# --------------------------------------------------------------------------

class JavaFoil:
    def __init__(self, folder=None, java=None):
        self.folder, self.java, self.ver, self.js, self.java_ver = folder, java, "", False, ""
        self.lock = threading.RLock()
        self.proc = None
        self.wd = None
        self.on_run = None
        self._log = []

    # -- processo ------------------------------------------------------------
    @property
    def ready(self):
        return bool(self.folder and self.java)

    def _start(self):
        if self.proc and self.proc.poll() is None:
            return
        if not self.ready:
            raise JavaFoilError(_t("O JavaFoil não está ligado. Vê o separador JavaFoil para saber o que falta."))
        self.wd = self.wd or tempfile.mkdtemp(prefix="foilstudio_jf_")
        cp = os.pathsep.join([host_dir(), os.path.join(self.folder, "javafoil.jar"), os.path.join(self.folder, "mhclasses.jar")])
        try:
            self.proc = subprocess.Popen([self.java, "-Xmx512m", "-cp", cp, "FoilHost", self.path("javafoil.log")], cwd=self.wd,
                                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                         creationflags=NO_WINDOW)
        except OSError as ex:
            raise JavaFoilError(_t("Não consegui abrir o Java em {0}.\n{1}").format(self.java, ex))
        self.q = queue.Queue()
        threading.Thread(target=self._reader, args=(self.proc, self.q), daemon=True).start()
        r = self._next(40)
        if r[0] != "READY":
            self.stop()
            raise JavaFoilError(_t("O JavaFoil não arrancou com este Java")
                                + (": " + r[1] if len(r) > 1 and r[1] else "") + _t(". Usa um Java entre 8 e 25, de preferência o 8."))
        self.ver, self.js, self.java_ver = r[1], r[2] == "1", r[3]

    @staticmethod
    def _reader(proc, q):
        for l in proc.stdout:
            q.put(l.decode("utf-8", "replace").rstrip("\r\n").split("\t"))
        q.put(None)

    def _next(self, timeout, job=None):
        t0 = time.time()
        while True:
            if job is not None and job.cancelled:
                self.stop()
                raise Cancelled("cancelado")
            try:
                r = self.q.get(timeout=.1)
            except queue.Empty:
                if time.time() - t0 > timeout:
                    self.stop()
                    raise JavaFoilError(_t("O JavaFoil deixou de responder e foi reiniciado. Tenta de novo com um intervalo menor."))
                continue
            if r is None:
                self.proc = None
                raise JavaFoilError(_t("O processo do JavaFoil terminou inesperadamente. Usa um Java entre 8 e 25, de preferência o 8."))
            return r

    def stop(self):
        p, self.proc = self.proc, None
        if p:
            try:
                p.kill()
            except OSError:
                pass

    def close(self):
        self.stop()
        if self.wd:
            time.sleep(.05)
            shutil.rmtree(self.wd, ignore_errors=True)
            self.wd = None

    def path(self, name):
        return os.path.join(self.wd, name)

    def cmd(self, card, method, *args, timeout=60, job=None, check=True):
        a = [card, method] + [",".join(map(str, x)) if isinstance(x, (list, tuple)) else repr(x) if isinstance(x, float) else str(x)
                              for x in args]
        line = "\t".join(s.replace("\t", " ").replace("\n", " ") for s in a)
        if card != "script":
            self._log.append(f"{card}.{method}({', '.join(a[2:])})")
        try:
            self.proc.stdin.write((line + "\n").encode("utf-8"))
            self.proc.stdin.flush()
        except (OSError, AttributeError):
            self.proc = None
            raise JavaFoilError(_t("O processo do JavaFoil terminou inesperadamente."))
        r = self._next(timeout, job)
        dlg = r[2].strip() if len(r) > 2 else ""
        if r[0] != "OK" or (check and r[1] == "false"):
            raise JavaFoilError(_t("O JavaFoil recusou {0}.{1}.").format(card, method) + (f"\n{dlg}" if dlg else "") + (f"\n{r[1]}" if r[0] == "ERR" else ""))
        return dlg

    def _out(self, name):
        p = self.path(name)
        if os.path.exists(p):
            os.remove(p)
        return p

    def _read(self, p):
        try:
            with open(p, "rb") as f:
                return f.read().decode("latin-1")
        except OSError:
            raise JavaFoilError(_t("O JavaFoil não escreveu o resultado."))

    def _run(self, title, fn, job=None):
        with self.lock:
            if job is not None and job.cancelled:
                raise Cancelled("cancelado")
            self._start()
            self._log = []
            t0, ok = time.time(), True
            try:
                return fn()
            except Exception as ex:
                ok = False
                self._log.append(f"→ {ex}")
                raise
            finally:
                if self.on_run:
                    self.on_run(dict(title=title, exe=os.path.join(self.folder, "javafoil.jar"), script="\n".join(self._log),
                                     output="" if ok else "erro", time=time.time() - t0, engine="JavaFoil"))

    def check(self):
        return self._run(_t("Ligação ao JavaFoil"), lambda: self.ver)

    # -- estado ---------------------------------------------------------------
    def _load(self, els):
        p = self.path("geo.txt")
        write_elements(p, els)
        self.cmd("Geometry", "Open", p)
        self.cmd("Modify", "Select", list(range(1, len(els) + 1)))

    def _options(self, o: JfOptions, mach=0.0):
        if mach >= 1:
            raise JavaFoilError(_t("O JavaFoil só calcula abaixo de Mach 1."))
        c = lambda *a: self.cmd("Options", *a, check=False)
        c("MachNumber", float(mach))
        c("StallModel", o.stall)
        c("TransitionModel", o.transition + 1)     # conta a partir de 1
        c("AspectRatio", int(o.aspect))
        c("SweepAngle", float(o.sweep))
        c("HeightOverSpan", float(o.hos))
        c("Density", float(o.density))
        c("GroundEffect", o.surface)
        self.cmd("Modify", "SetPivot", o.pivot[0] * 100., o.pivot[1] * 100., check=False)      # o cartão usa % da corda

    # -- geometria ------------------------------------------------------------
    def _saved(self):
        p = self._out("out.txt")
        self.cmd("Geometry", "Save", p)
        return read_elements(self._read(p))

    def create(self, kind, points, params, closed=True, job=None):
        def f():
            self.cmd("Geometry", "CreateAirfoil", kind, points, *[float(v) for v in params], int(closed), job=job)
            return self._saved()
        n, b = self._run(_t("Gerador de perfis"), f, job)
        return n, b[0]

    def modify(self, els, sel, steps, pivot=(0.25, 0.0), job=None):
        """steps: [(método, args…)] do cartão Modify, aplicados aos elementos sel (a partir de 0)."""
        def f():
            self._load(els)
            self.cmd("Modify", "SetPivot", pivot[0] * 100., pivot[1] * 100., check=False)
            self.cmd("Modify", "Select", [i + 1 for i in sel])
            for s in steps:
                self.cmd("Modify", *s, job=job)
            return self._saved()[1]
        return self._run(_t("Modificar geometria"), f, job)

    def export(self, els, path):
        """O formato depende da extensão: .txt, .xml, .dxf ou .igs."""
        ext = os.path.splitext(path)[1].lower() or ".txt"

        def f():
            self._load(els)
            p = self._out("exp" + ext)
            self.cmd("Geometry", "Save", p)
            if not os.path.exists(p):
                raise JavaFoilError(_t("O JavaFoil não escreveu o ficheiro."))
            shutil.copyfile(p, path)
        self._run(_t("Exportar geometria"), f)

    def import_(self, path):
        def f():
            p = self.path("imp" + os.path.splitext(path)[1].lower())
            shutil.copyfile(path, p)
            self.cmd("Geometry", "Open", p)
            return self._saved()
        return self._run(_t("Importar geometria"), f)

    # -- análise ----------------------------------------------------------------
    def velocity(self, els, o, mach, a0, a1, da, quantity=1, job=None):
        """quantity: 0 v/V, 1 Cp, 2 Mach local."""
        def f():
            self._load(els)
            self._options(o, mach)
            self.cmd("Velocity", "Analyze", float(a0), float(a1), float(da), 0, job=job)
            p = self._out("vel.txt")
            self.cmd("Velocity", "Save", p, quantity)
            return parse_velocity(self._read(p))
        return self._run(_t("Velocidade na superfície"), f, job)

    def boundary(self, els, o, mach, alpha, re_, xtu=1.0, xtl=1.0, job=None):
        def f():
            self._load(els)
            self._options(o, mach)
            self.cmd("BoundaryLayer", "Analyze", float(alpha), float(re_), xtu * 100., xtl * 100., o.rough, job=job)
            p = self._out("bl.txt")
            self.cmd("BoundaryLayer", "Save", p)
            return parse_bl(self._read(p))
        return self._run(_t("Camada limite"), f, job)

    def polar(self, els, o, mach, res, a0, a1, da, xtu=1.0, xtl=1.0, sel=None, job=None, progress=None):
        """Uma polar por Reynolds. sel: elementos a contar nos coeficientes (a partir de 0), ou todos."""
        def f():
            self._load(els)
            self._options(o, mach)
            if sel is not None:
                self.cmd("Modify", "Select", [i + 1 for i in sel])
            out = []
            n = int(math.floor((a1 - a0) / da + 1e-6)) + 1
            for k, r in enumerate(res):
                parts = []
                for i in range(0, max(n, 1), 200):     # o JavaFoil recusa polares com muitos pontos: faz-se aos bocados
                    lo, hi = (a0, a1) if n <= 200 else (round(a0 + i * da, 6), round(a0 + (min(i + 200, n) - 1) * da, 6))
                    self.cmd("Polar", "Analyze", float(r), float(r), 100000., float(lo), float(hi), float(da), xtu * 100., xtl * 100.,
                             o.rough, 0, job=job, timeout=180)
                    p = self._out("pol.txt")
                    self.cmd("Polar", "Save", p)
                    q = parse_polar(self._read(p))
                    if len(q["alpha"]) == min(200, n - i):     # o ficheiro traz o ângulo arredondado a 0,1°
                        q["alpha"] = np.round(a0 + (i + np.arange(len(q["alpha"]))) * da, 6)
                    parts.append(q)
                out.append(parts[0] if len(parts) == 1 else {q: np.concatenate([x[q] for x in parts]) for q in parts[0]})
                if progress:
                    progress(k + 1)
            return out
        return self._run("Polar", f, job)

    def aircraft(self, els, o, wl, a, chord, xtu=1.0, xtl=1.0, job=None):
        def f():
            self._load(els)
            self._options(o, 0)
            self.cmd("Aircraft", "Analyze", *map(float, wl), *map(float, a), float(chord), xtu * 100., xtl * 100., o.rough, 0,
                     job=job, timeout=180)
            p = self._out("air.txt")
            self.cmd("Aircraft", "Save", p)
            return self._read(p)
        return self._run(_t("Carga alar constante"), f, job)

    def inverse(self, el, o, alpha, target=None, steps=200, relax=.25, job=None):
        """Projeto inverso do cartão Design, um perfil, incompressível. Sem target devolve só o Cp atual.
        Devolve (coordenadas, Cp por ponto)."""
        def cp():
            p = self._out("cp.xml")
            self.cmd("Design", "SaveTarget", p, check=False)
            return np.array([float(v) for v in re.findall(r"<cp>([^<]+)</cp>", self._read(p))])

        def f():
            # O Design só resolve a 0°: roda-se o perfil para dentro do vento e no fim desfaz-se a rotação
            self._load([Element(el.name, rotate(el.xy, -alpha, (.25, 0)))])
            self._options(JfOptions(), 0)
            self.cmd("Design", "Init", 0., check=False)
            if target is None:
                return el.xy, cp()
            for i, v in enumerate(target):          # o LoadTarget da versão 2.25 falha com o ficheiro que ela própria grava
                self.cmd("Design", "SetTarget", i, float(v), check=False)
            self.cmd("Design", "Design", int(steps), float(relax), check=False, timeout=180, job=job)
            xy = rotate(self._saved()[1][0], alpha, (.25, 0))
            self.cmd("Design", "Init", 0., check=False)
            return xy, cp()
        return self._run(_t("Projeto inverso"), f, job)

    def field(self, els, o, mach, alpha, size=200, nx=60, ny=40, job=None):
        def f():
            self._load(els)
            self._options(o, mach)
            self.cmd("Flowfield", "Analyze", float(alpha), size, 1, nx, ny, 1, 0, 0, 0, 0, 0, 1, job=job, timeout=120)
            p = self._out("flow.txt")
            self.cmd("Flowfield", "Save", p)
            return np.array([v for v in map(_floats, self._read(p).splitlines()) if v and len(v) == 6])
        return self._run(_t("Campo de velocidade"), f, job)

    def script(self, text, els, o, job=None):
        def f():
            if not self.js:
                raise JavaFoilError(_t("Este Java não tem motor de JavaScript. Os scripts precisam de um Java entre 8 e 14."))
            self._load(els)
            self._options(o)
            p = self.path("script.jfscript")
            with open(p, "w", encoding="utf-8") as h:
                h.write(text)
            dlg = self.cmd("script", p, timeout=300, job=job, check=False)
            self._log += text.splitlines()
            p = self._out("pol.txt")
            self.cmd("Polar", "Save", p, check=False)
            return dlg, self._saved()[1], self._read(p) if os.path.exists(p) else ""
        return self._run("Script", f, job)


# --------------------------------------------------------------------------
# Leitura das tabelas
# --------------------------------------------------------------------------

def parse_velocity(txt):
    r = dict(elements=[], alphas=[], cps=None, mcr=None)
    cur = None
    for l in txt.splitlines():
        p = [q.strip() for q in l.split("\t")]
        if re.match(r"\s*Element\s*:?\s*\t\s*\d+", l):
            cur = []
            r["elements"].append(cur)
        elif len(p) > 2 and p[1].startswith("Angle"):
            r["alphas"] = [float(v) for v in p[2:] if v]
        elif len(p) > 2 and p[1].startswith("Cp*"):
            r["cps"] = [_f(v) for v in p[2:] if v]
        elif len(p) > 2 and p[1].startswith("M cr"):
            r["mcr"] = [_f(v) for v in p[2:] if v]
        else:
            v = _floats(l)
            if v and len(v) >= 3 and cur is not None:
                cur.append(v)
    r["elements"] = [np.array(e) for e in r["elements"] if e]
    if not r["elements"]:
        raise JavaFoilError(_t("O JavaFoil não devolveu a distribuição de velocidade."))
    return r


def _f(s):
    try:
        return float(s)
    except ValueError:
        return float("nan")


BL_COLS = ["x", "y", "v", "d1", "d2", "d3", "re2", "cf", "h12", "h32", "state", "y1"]


def parse_bl(txt):
    els, cur, last = [], None, None
    for l in txt.splitlines():
        p = l.split("\t")
        if len(p) >= 12 and re.match(r"\s*-?\d", p[0]):
            if cur is None:
                cur = []
                els.append(cur)
            cur.append([_f(v) if i != 10 else v.strip() for i, v in enumerate(p[:12])])
        elif p[0].strip() != "[-]":
            cur = None
    if not els:
        raise JavaFoilError(_t("O JavaFoil não devolveu a camada limite."))
    return [{k: (np.array([r[i] for r in e]) if k != "state" else [r[i] for r in e]) for i, k in enumerate(BL_COLS)} for e in els]


JF_POLAR = ["alpha", "cl", "cd", "cm", "xtr_top", "xtr_bot", "xsep_top", "xsep_bot", "ld", "xac", "xcp"]


def parse_polar(txt):
    rows = [v for v in (_row(l) for l in txt.splitlines()) if v]
    if not rows:
        raise JavaFoilError(_t("O JavaFoil não devolveu nenhum ponto da polar."))
    a = np.array(rows)
    return {k: a[:, i] for i, k in enumerate(JF_POLAR) if k != "ld"}


def _row(l):
    p = l.split("\t")
    if len(p) < 11 or not re.match(r"\s*-?\d", p[0]):
        return None
    return [_f(v) for v in p[:11]]
