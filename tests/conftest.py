"""pytest가 프로젝트 루트의 modules/, utils/ 패키지를 찾을 수 있도록 경로를 추가한다."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
