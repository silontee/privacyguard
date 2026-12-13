"""
개인정보 보호 처리 모듈 (담당: 팀원 1)

지정된 박스 영역에 아래 세 가지 처리 중 하나를 적용한다.
    1. 모자이크 (Pixelation)  : 작게 줄였다가 다시 키워 픽셀을 뭉갠다
    2. 가우시안 블러 (Gaussian Blur) : 주변 픽셀과 섞어 흐리게 만든다
    3. 검은색 마스킹 (Black Mask) : 영역을 검은색으로 채운다

원본 이미지는 절대 수정하지 않고 항상 복사본을 만들어 처리한다.
"""

import cv2
import numpy as np

METHOD_MOSAIC = "mosaic"
METHOD_BLUR = "blur"
METHOD_BLACK = "black"

# UI에 보여줄 한국어 이름
METHOD_LABELS = {
    METHOD_MOSAIC: "모자이크",
    METHOD_BLUR: "가우시안 블러",
    METHOD_BLACK: "검은색 마스킹",
}

STRENGTH_MIN = 1
STRENGTH_MAX = 10
STRENGTH_DEFAULT = 6


def pixelate(region: np.ndarray, strength: int) -> np.ndarray:
    """
    모자이크 처리.

    영역을 가로 blocks 칸으로 줄였다가(INTER_LINEAR) 원래 크기로 키우면(INTER_NEAREST)
    한 칸이 하나의 큰 사각형 픽셀이 된다. 강도가 높을수록 칸 수가 적어져 더 뭉개진다.
        강도 1  -> 가로 20칸
        강도 10 -> 가로 2칸
    """
    h, w = region.shape[:2]
    blocks = max(2, 22 - 2 * int(strength))
    small_w = max(1, min(w, blocks))
    small_h = max(1, min(h, round(blocks * h / w)))
    small = cv2.resize(region, (small_w, small_h), interpolation=cv2.INTER_LINEAR)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)


def gaussian_blur(region: np.ndarray, strength: int) -> np.ndarray:
    """
    가우시안 블러 처리.

    커널 크기를 영역 크기에 비례하게 정해서, 작은 얼굴/큰 얼굴 모두 비슷하게 흐려지도록 한다.
    GaussianBlur의 커널 크기는 반드시 홀수여야 하므로 `| 1` 로 홀수로 만든다.
    """
    h, w = region.shape[:2]
    kernel = int(min(h, w) * int(strength) / 10) | 1
    kernel = max(3, kernel)
    blurred = cv2.GaussianBlur(region, (kernel, kernel), 0)
    # 강도가 높으면 한 번 더 흐려서 윤곽까지 확실히 지운다
    if strength >= 7:
        blurred = cv2.GaussianBlur(blurred, (kernel, kernel), 0)
    return blurred


def black_mask(region: np.ndarray) -> np.ndarray:
    """검은색 마스킹: 같은 크기의 0(검은색) 배열을 반환한다."""
    return np.zeros_like(region)


def apply_protection(image_bgr: np.ndarray, boxes: list, method: str, strength: int = STRENGTH_DEFAULT) -> np.ndarray:
    """
    이미지의 모든 박스 영역에 선택한 보호 처리를 적용한 '새 이미지'를 반환한다.

    Args:
        image_bgr: 원본 BGR 이미지 (수정되지 않음)
        boxes: (x, y, w, h) 리스트 (자동 탐지 + 수동 지정 영역)
        method: METHOD_MOSAIC / METHOD_BLUR / METHOD_BLACK
        strength: 1~10 (검은색 마스킹은 강도와 무관)

    Raises:
        ValueError: 알 수 없는 처리 방식일 때
    """
    if method not in METHOD_LABELS:
        raise ValueError(f"지원하지 않는 처리 방식입니다: {method}")

    result = image_bgr.copy()
    img_h, img_w = result.shape[:2]

    for x, y, w, h in boxes:
        # 이미지 밖 좌표를 잘라내고, 크기가 0인 박스는 건너뛴다
        x1, y1 = max(0, int(x)), max(0, int(y))
        x2, y2 = min(img_w, int(x + w)), min(img_h, int(y + h))
        if x2 <= x1 or y2 <= y1:
            continue

        region = result[y1:y2, x1:x2]
        if method == METHOD_MOSAIC:
            result[y1:y2, x1:x2] = pixelate(region, strength)
        elif method == METHOD_BLUR:
            result[y1:y2, x1:x2] = gaussian_blur(region, strength)
        else:
            result[y1:y2, x1:x2] = black_mask(region)

    return result
