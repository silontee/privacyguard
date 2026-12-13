"""
수동 영역 지정 모듈 (담당: 팀원 1)

자동 탐지가 놓친 얼굴이나 전화번호·차량번호·이름표 같은 개인정보를
사용자가 직접 사각형으로 지정해 가릴 수 있게 한다.

이 모듈은 '영역 목록(list)'만 다루는 순수 함수로 구성되어 있다.
목록을 어디에 저장할지(st.session_state)는 app.py가 결정한다.
그래서 Streamlit 없이도 pytest로 바로 테스트할 수 있다.
"""

MIN_REGION_SIZE = 2  # 이보다 작은 영역은 실수로 보고 무시한다


def normalize_region(x: int, y: int, w: int, h: int, image_shape: tuple) -> tuple[int, int, int, int] | None:
    """
    사용자가 입력한 영역을 이미지 범위 안으로 잘라서 정리한다.

    Returns:
        정리된 (x, y, w, h). 이미지 밖이거나 너무 작으면 None.
    """
    img_h, img_w = image_shape[:2]
    left = max(0, int(x))
    top = max(0, int(y))
    right = min(img_w, int(x) + int(w))
    bottom = min(img_h, int(y) + int(h))

    if right - left < MIN_REGION_SIZE or bottom - top < MIN_REGION_SIZE:
        return None
    return left, top, right - left, bottom - top


def add_region(regions: list, box: tuple, image_shape: tuple) -> tuple[list, bool]:
    """
    영역을 목록 끝에 추가한 '새 목록'을 반환한다. (기존 목록은 바꾸지 않음)

    Returns:
        (새 목록, 추가 성공 여부). 잘못된 영역이거나 이미 같은 영역이 있으면 False.
    """
    region = normalize_region(*box, image_shape)
    if region is None or region in regions:
        return list(regions), False
    return list(regions) + [region], True


def undo_last_region(regions: list) -> list:
    """마지막으로 추가한 영역을 뺀 새 목록을 반환한다 (실행 취소)."""
    return list(regions[:-1])


def clear_regions() -> list:
    """모든 수동 영역을 지운다 (초기화)."""
    return []
