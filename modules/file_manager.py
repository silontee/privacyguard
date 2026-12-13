"""
파일 입출력 모듈 (담당: 팀원 2)

업로드 이미지 읽기, 결과 이미지 저장(EXIF 제거), ZIP 묶기를 담당한다.
모든 처리는 메모리(BytesIO)에서만 하고 디스크에 이미지를 저장하지 않는다.

[뼈대 버전] 아래 TODO를 구현하세요.
"""

import io
import zipfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

SUPPORTED_EXTENSIONS = ["jpg", "jpeg", "png", "webp"]


class ImageLoadError(Exception):
    """이미지를 읽을 수 없을 때 발생하는 예외 (손상 파일, 지원하지 않는 형식 등)."""


def load_image(data: bytes) -> np.ndarray:
    """
    업로드된 파일 바이트를 OpenCV BGR 이미지로 변환한다.

    TODO(팀원 2):
        - 손상 파일이면 ImageLoadError 발생
        - 스마트폰 사진 회전(EXIF Orientation) 보정: ImageOps.exif_transpose
    """
    rgb = np.array(Image.open(io.BytesIO(data)).convert("RGB"))
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def get_extension(filename: str) -> str:
    """파일명에서 소문자 확장자를 꺼낸다."""
    return Path(filename).suffix.lower().lstrip(".") or "png"


def encode_image(image_bgr: np.ndarray, extension: str = "png") -> bytes:
    """
    BGR 이미지를 파일 바이트로 변환한다.

    TODO(팀원 2): 확장자에 맞는 형식(JPEG/PNG/WEBP)으로 저장, EXIF 제거 확인
    """
    ok, buffer = cv2.imencode(".png", image_bgr)
    return buffer.tobytes()


def make_output_filename(original_name: str) -> str:
    """결과 파일명. 원본을 덮어쓰지 않도록 '_protected'를 붙인다."""
    # TODO(팀원 2): 확장자를 실제 저장 형식과 맞추기
    return f"{Path(original_name).stem}_protected.png"


def build_zip(files: list[tuple[str, bytes]]) -> bytes:
    """
    (파일명, 바이트) 목록을 메모리에서 ZIP으로 묶는다.

    TODO(팀원 2): 같은 파일명이 있으면 번호를 붙여 덮어쓰기 방지
    """
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in files:
            archive.writestr(name, data)
    return buffer.getvalue()
