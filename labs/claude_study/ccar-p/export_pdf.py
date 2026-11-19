from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from export_exam import export

if __name__ == "__main__":
    export(Path(__file__).resolve().parent)
