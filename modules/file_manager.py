"""
파일 입출력 모듈 (담당: 팀원 2)

- 업로드된 이미지 바이트를 OpenCV 이미지로 변환 (손상 파일 검사 포함)
- 처리 결과를 이미지 바이트로 변환 (EXIF 등 메타데이터 제거)
- 여러 결과를 ZIP 파일로 묶기

개인정보 보호를 위해 모든 처리는 메모리(BytesIO)에서만 하며,
디스크에 이미지를 저장하지 않는다.
"""

import io
import zipfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

SUPPORTED_EXTENSIONS = ["jpg", "jpeg", "png", "webp"]

# 확장자 -> Pillow 저장 포맷
_PIL_FORMATS = {"jpg": "JPEG", "jpeg": "JPEG", "png": "PNG", "webp": "WEBP"}

# 압축 폭탄(지나치게 큰 이미지) 방지: 약 1억 픽셀까지만 허용
MAX_PIXELS = 100_000_000


class ImageLoadError(Exception):
    """이미지를 읽을 수 없을 때 발생하는 예외 (손상 파일, 지원하지 않는 형식 등)."""


def load_image(data: bytes) -> np.ndarray:
    """
    업로드된 파일 바이트를 OpenCV BGR 이미지로 변환한다.

    - 스마트폰 사진은 EXIF 회전 정보가 있으므로 실제 보이는 방향으로 회전시킨다.
    - 흑백/투명도(PNG 알파) 이미지도 RGB 3채널로 맞춘다.

    Raises:
        ImageLoadError: 손상되었거나 이미지가 아닌 파일
    """
    if not data:
        raise ImageLoadError("빈 파일입니다.")
    try:
        with Image.open(io.BytesIO(data)) as pil_image:
            if pil_image.width * pil_image.height > MAX_PIXELS:
                raise ImageLoadError("이미지 해상도가 너무 큽니다.")
            pil_image.load()  # 실제로 픽셀을 읽어서 손상 여부를 확인
            pil_image = ImageOps.exif_transpose(pil_image)
            rgb = np.array(pil_image.convert("RGB"))
    except ImageLoadError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as error:
        raise ImageLoadError("이미지 파일이 손상되었거나 지원하지 않는 형식입니다.") from error

    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def get_extension(filename: str) -> str:
    """파일명에서 소문자 확장자를 꺼낸다. 지원하지 않으면 png."""
    ext = Path(filename).suffix.lower().lstrip(".")
    return ext if ext in _PIL_FORMATS else "png"


def encode_image(image_bgr: np.ndarray, extension: str = "png") -> bytes:
    """
    BGR 이미지를 파일 바이트로 변환한다.

    픽셀 배열에서 새 Pillow 이미지를 만들고 exif 인자 없이 저장하므로
    촬영 위치(GPS), 기기 정보 등 원본 메타데이터가 결과 파일에 남지 않는다.
    해상도는 그대로 유지된다.
    """
    pil_format = _PIL_FORMATS.get(extension.lower(), "PNG")
    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    buffer = io.BytesIO()
    options = {"quality": 95} if pil_format in ("JPEG", "WEBP") else {}
    Image.fromarray(rgb).save(buffer, format=pil_format, **options)
    return buffer.getvalue()


def make_output_filename(original_name: str) -> str:
    """
    결과 파일명을 만든다. 원본을 덮어쓰지 않도록 '_protected'를 붙인다.
    예) photo.jpg -> photo_protected.jpg
    """
    path = Path(original_name)
    return f"{path.stem}_protected.{get_extension(original_name)}"


def build_zip(files: list[tuple[str, bytes]]) -> bytes:
    """
    (파일명, 바이트) 목록을 메모리에서 ZIP으로 묶는다.
    같은 이름이 있으면 photo_protected(2).jpg 처럼 번호를 붙여 덮어쓰기를 막는다.
    """
    buffer = io.BytesIO()
    used_names = set()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in files:
            unique_name = name
            counter = 2
            while unique_name in used_names:
                path = Path(name)
                unique_name = f"{path.stem}({counter}){path.suffix}"
                counter += 1
            used_names.add(unique_name)
            archive.writestr(unique_name, data)
    return buffer.getvalue()
