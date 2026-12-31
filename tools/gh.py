"""pyghidra helper, one Ghidra project per executable (so games can run in parallel).
usage: gh.py PROG setup | gh.py PROG decomp ADDR.. | gh.py PROG xrefs ADDR
PROG: m; `all` decompiles every function to stdout"""
import os, sys

os.environ.setdefault('GHIDRA_INSTALL_DIR', '/opt/homebrew/opt/ghidra/libexec')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROGS = {'m': 'orig/SLPM_861.43'}
NAME = sys.argv[1]
PROJ = os.path.join(ROOT, 'work', 'ghidra', NAME)
EXE = os.path.join(ROOT, 'work', PROGS[NAME])
LANG = 'MIPS:LE:32:default'

import pyghidra
pyghidra.start()
from ghidra.base.project import GhidraProject  # noqa: E402
from ghidra.program.flatapi import FlatProgramAPI  # noqa: E402
from ghidra.app.decompiler import DecompInterface  # noqa: E402
from ghidra.util.task import TaskMonitor  # noqa: E402
from java.io import File  # noqa: E402


def project():
    os.makedirs(PROJ, exist_ok=True)
    if os.path.exists(os.path.join(PROJ, 'p.gpr')):
        return GhidraProject.openProject(PROJ, 'p')
    return GhidraProject.createProject(PROJ, 'p', False)


def import_raw(gp, name, blob, base):
    from ghidra.program.model.lang import LanguageID
    from ghidra.program.util import DefaultLanguageService
    raw = os.path.join(PROJ, name + '.raw')
    open(raw, 'wb').write(blob)
    lang = DefaultLanguageService.getLanguageService().getLanguage(LanguageID(LANG))
    prog = gp.importProgram(File(raw), lang, lang.getDefaultCompilerSpec())
    tx = prog.startTransaction('rebase')
    prog.setImageBase(prog.getAddressFactory().getDefaultAddressSpace().getAddress(base), True)
    prog.endTransaction(tx, True)
    gp.analyze(prog)
    gp.saveAs(prog, '/', name, True)
    return prog


def open_prog(gp, name):
    return gp.openProgram('/', name, False)


def func_at(prog, a):
    fm = prog.getFunctionManager()
    addr = prog.getAddressFactory().getDefaultAddressSpace().getAddress(a)
    f = fm.getFunctionContaining(addr)
    if f is None:
        from ghidra.app.cmd.function import CreateFunctionCmd
        tx = prog.startTransaction('mkfunc')
        CreateFunctionCmd(addr).applyTo(prog)
        prog.endTransaction(tx, True)
        f = fm.getFunctionContaining(addr)
    return f


def decomp(prog, addrs):
    di = DecompInterface(); di.openProgram(prog)
    for a in addrs:
        f = func_at(prog, a)
        if f is None: print(f'// no function at {a:08x}'); continue
        r = di.decompileFunction(f, 60, TaskMonitor.DUMMY)
        print(f'// ===== {f.getName()} @ {f.getEntryPoint()} =====')
        print(r.getDecompiledFunction().getC() if r.decompileCompleted() else '// decompile failed: ' + r.getErrorMessage())


def xrefs(prog, a):
    addr = prog.getAddressFactory().getDefaultAddressSpace().getAddress(a)
    fm = prog.getFunctionManager()
    for r in prog.getReferenceManager().getReferencesTo(addr):
        f = fm.getFunctionContaining(r.getFromAddress())
        print(r.getFromAddress(), r.getReferenceType(), f.getName() if f else '-')


if __name__ == '__main__':
    cmd, args = sys.argv[2], sys.argv[3:]
    gp = project()
    try:
        if cmd == 'setup':
            exe = open(EXE, 'rb').read()
            import_raw(gp, NAME, exe[0x800:], int.from_bytes(exe[0x18:0x1c], 'little'))
        else:
            prog = open_prog(gp, NAME)
            if cmd == 'decomp': decomp(prog, [int(x, 16) for x in args])
            elif cmd == 'all': decomp(prog, [f.getEntryPoint().getOffset() for f in prog.getFunctionManager().getFunctions(True)])
            elif cmd == 'xrefs':
                for x in args: print('->', x); xrefs(prog, int(x, 16))
            gp.save(prog)
    finally:
        gp.close()
