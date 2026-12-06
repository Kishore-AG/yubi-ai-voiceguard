"""Compile the package and run the sample audit with one standard-library command."""
from pathlib import Path
import compileall,sys
ROOT=Path(__file__).resolve().parent
if not compileall.compile_dir(str(ROOT/"src"),quiet=1,force=True):
    raise SystemExit("source compilation failed")
sys.path.insert(0,str(ROOT/"src"))
from voiceguard.postcall_cli import main
raise SystemExit(main([]))
