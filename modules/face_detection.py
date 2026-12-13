"""
얼굴 자동 탐지 모듈 (담당: 팀원 1)

OpenCV에 기본 포함된 Haar Cascade 모델로 이미지 속 얼굴 위치를 찾는다.
좌표 형식: 모든 박스는 (x, y, w, h) 튜플이다.

[뼈대 버전] 아래 TODO를 구현하세요. 함수 이름과 입출력 형식은 TEAM_GUIDE.md 참고.
"""

import cv2
import numpy as np

CASCADE_FILE = "haarcascade_frontalface_default.xml"

# 민감도 슬라이더 범위 (UI와 공유)
SENSITIVITY_MIN = 1
SENSITIVITY_MAX = 10
SENSITIVITY_DEFAULT = 7


def detect_faces(image_bgr: np.ndarray, sensitivity: int = SENSITIVITY_DEFAULT) -> list[tuple[int, int, int, int]]:
    """
    이미지에서 얼굴을 찾아 (x, y, w, h) 리스트로 반환한다. 얼굴이 없으면 빈 리스트.

    TODO(팀원 1):
        1. cv2.CascadeClassifier(cv2.data.haarcascades + CASCADE_FILE) 로 모델 불러오기
        2. 흑백 변환 + 히스토그램 평활화
        3. detectMultiScale 로 탐지 (민감도 -> minNeighbors 변환)
        4. 큰 이미지는 축소해서 탐지하고 좌표를 원래 크기로 복원
    """
    return []


def expand_box(box: tuple[int, int, int, int], margin_percent: float, image_shape: tuple) -> tuple[int, int, int, int]:
    """
    박스를 상하좌우로 margin_percent(%)만큼 넓힌다.

    TODO(팀원 1): 여백 적용 + 이미지 밖으로 나가지 않게 자르기
    """
    return box


def draw_boxes(image_bgr: np.ndarray, boxes: list, color: tuple = (235, 99, 37), thickness: int = 2) -> np.ndarray:
    """박스를 사각형으로 그린 '미리보기용' 복사본을 반환한다. 원본은 바꾸지 않는다."""
    preview = image_bgr.copy()
    for x, y, w, h in boxes:
        cv2.rectangle(preview, (x, y), (x + w, y + h), color, thickness)
    return preview
