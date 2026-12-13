"""
개인정보 보호 처리 모듈 (담당: 팀원 1)

지정된 박스 영역에 모자이크 / 가우시안 블러 / 검은색 마스킹 중 하나를 적용한다.
원본 이미지는 수정하지 않고 항상 복사본을 만들어 처리한다.

[뼈대 버전] 현재는 모든 방식이 검은색으로만 처리된다. 아래 TODO를 구현하세요.
"""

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


def apply_protection(image_bgr: np.ndarray, boxes: list, method: str, strength: int = STRENGTH_DEFAULT) -> np.ndarray:
    """
    이미지의 모든 박스 영역에 선택한 보호 처리를 적용한 '새 이미지'를 반환한다.

    TODO(팀원 1):
        - pixelate(region, strength): 축소 후 INTER_NEAREST 로 확대 (모자이크)
        - gaussian_blur(region, strength): 영역 크기에 비례한 홀수 커널로 cv2.GaussianBlur
        - 이미지 밖 좌표 자르기, 알 수 없는 method 는 ValueError
    """
    result = image_bgr.copy()
    for x, y, w, h in boxes:
        result[y:y + h, x:x + w] = 0
    return result
