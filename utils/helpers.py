"""
여러 모듈에서 공통으로 쓰는 작은 도우미 함수 모음 (담당: 팀장)
"""

from pathlib import Path

import cv2
import numpy as np


def format_file_size(num_bytes: int) -> str:
    """바이트 수를 읽기 쉬운 문자열로 바꾼다. 예) 1536 -> '1.5 KB'"""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB"):
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


def to_rgb(image_bgr: np.ndarray) -> np.ndarray:
    """OpenCV(BGR) 이미지를 화면 표시용 RGB로 바꾼다. Streamlit/Pillow는 RGB를 사용한다."""
    return cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)


def read_text(path: str | Path) -> str:
    """UTF-8 텍스트 파일을 읽는다. 파일이 없으면 빈 문자열."""
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError:
        return ""
