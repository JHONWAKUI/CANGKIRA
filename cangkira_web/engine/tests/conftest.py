import os
os.environ["LOGIN_LOKAL"] = "0"  # tes inti berjalan tanpa login
import os, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/uji.db"
