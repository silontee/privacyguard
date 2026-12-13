"""
얼굴 자동 탐지 모듈 (담당: 팀원 1)

OpenCV에 기본 포함된 Haar Cascade 모델(haarcascade_frontalface_default.xml)로
이미지 속 얼굴 위치를 찾는다. 별도의 모델 학습이나 다운로드가 필요 없다.

좌표 형식: 모든 박스는 (x, y, w, h) 튜플이다.
    x, y : 왼쪽 위 꼭짓점 좌표
    w, h : 너비와 높이
"""

from functools import lru_cache

import cv2
import numpy as np

CASCADE_FILE = "haarcascade_frontalface_default.xml"

# 탐지 속도를 위해 긴 변이 이 크기보다 크면 축소해서 탐지한다 (결과 좌표는 원본 크기로 되돌림)
DETECTION_MAX_SIDE = 1280

# 민감도 슬라이더 범위 (UI와 공유)
SENSITIVITY_MIN = 1
SENSITIVITY_MAX = 10
SENSITIVITY_DEFAULT = 7


@lru_cache(maxsize=1)
def load_face_cascade() -> cv2.CascadeClassifier:
    """Haar Cascade 분류기를 한 번만 불러와 재사용한다."""
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + CASCADE_FILE)
    if cascade.empty():
        raise RuntimeError(f"얼굴 탐지 모델({CASCADE_FILE})을 불러오지 못했습니다.")
    return cascade


def sensitivity_to_min_neighbors(sensitivity: int) -> int:
    """
    민감도(1~10)를 Haar Cascade의 minNeighbors 값으로 바꾼다.

    minNeighbors는 '같은 위치에서 몇 번 이상 얼굴로 판정돼야 인정할지'를 뜻한다.
    값이 작을수록 더 많이 찾지만(민감) 오탐도 늘어난다.
        민감도 1  -> minNeighbors 12 (엄격)
        민감도 10 -> minNeighbors 3  (민감)
    """
    sensitivity = int(np.clip(sensitivity, SENSITIVITY_MIN, SENSITIVITY_MAX))
    return 13 - sensitivity


def detect_faces(image_bgr: np.ndarray, sensitivity: int = SENSITIVITY_DEFAULT) -> list[tuple[int, int, int, int]]:
    """
    이미지에서 얼굴을 찾아 (x, y, w, h) 리스트로 반환한다.

    처리 순서
        1. 큰 이미지는 축소 (속도 향상)
        2. 흑백 변환 + 히스토그램 평활화 (조명 차이 완화)
        3. detectMultiScale 로 여러 크기의 얼굴 탐지
        4. 축소했던 비율만큼 좌표를 원본 크기로 복원

    Args:
        image_bgr: OpenCV BGR 이미지 (H, W, 3)
        sensitivity: 탐지 민감도 1~10

    Returns:
        얼굴 박스 리스트. 얼굴이 없으면 빈 리스트.
    """
    if image_bgr is None or image_bgr.size == 0:
        return []

    height, width = image_bgr.shape[:2]
    scale = min(1.0, DETECTION_MAX_SIDE / max(height, width))
    small = cv2.resize(image_bgr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale < 1.0 else image_bgr

    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)

    # 너무 작은 영역은 오탐이 많으므로 짧은 변의 3% 이상만 얼굴로 본다 (최소 20px)
    min_side = max(20, int(min(gray.shape[:2]) * 0.03))

    faces = load_face_cascade().detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=sensitivity_to_min_neighbors(sensitivity),
        minSize=(min_side, min_side),
    )

    return [tuple(int(round(v / scale)) for v in face) for face in faces]


def expand_box(box: tuple[int, int, int, int], margin_percent: float, image_shape: tuple) -> tuple[int, int, int, int]:
    """
    박스를 상하좌우로 margin_percent(%)만큼 넓힌다. 이미지 밖으로 나가지 않게 자른다.

    Haar Cascade 박스는 이마~턱 정도만 잡기 때문에, 머리카락/귀까지 가리려면 여백이 필요하다.

    Args:
        box: (x, y, w, h)
        margin_percent: 0이면 그대로, 20이면 각 방향으로 박스 크기의 20%씩 확장
        image_shape: image.shape (높이, 너비, ...)
    """
    x, y, w, h = box
    img_h, img_w = image_shape[:2]
    pad_x = int(w * margin_percent / 100)
    pad_y = int(h * margin_percent / 100)

    left = max(0, x - pad_x)
    top = max(0, y - pad_y)
    right = min(img_w, x + w + pad_x)
    bottom = min(img_h, y + h + pad_y)
    return left, top, right - left, bottom - top


def draw_boxes(image_bgr: np.ndarray, boxes: list, color: tuple = (235, 99, 37), thickness: int = 0) -> np.ndarray:
    """
    박스를 사각형으로 그린 '미리보기용' 복사본을 반환한다. 원본은 바꾸지 않는다.
    다운로드 이미지에는 이 함수를 쓰지 않는다 (사각형이 저장되면 안 되므로).

    Args:
        color: BGR 색상. 기본값은 파란색 계열.
        thickness: 0이면 이미지 크기에 맞춰 자동 결정
    """
    preview = image_bgr.copy()
    if thickness <= 0:
        thickness = max(2, min(preview.shape[:2]) // 250)
    for x, y, w, h in boxes:
        cv2.rectangle(preview, (x, y), (x + w, y + h), color, thickness)
    return preview
