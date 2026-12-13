"""
수동 영역 지정 모듈 (담당: 팀원 1)

자동 탐지가 놓친 얼굴이나 전화번호·차량번호 등을 사용자가 직접 사각형으로 지정해 가린다.
영역 목록(list)만 다루는 순수 함수로 구성한다. 저장 위치(st.session_state)는 app.py가 정한다.

[뼈대 버전] 아래 TODO를 구현하세요.
"""


def add_region(regions: list, box: tuple, image_shape: tuple) -> tuple[list, bool]:
    """
    영역을 목록 끝에 추가한 '새 목록'과 성공 여부를 반환한다.

    TODO(팀원 1): 이미지 밖 좌표 자르기, 너무 작은 영역/중복 영역은 False 반환
    """
    return list(regions) + [tuple(int(v) for v in box)], True


def undo_last_region(regions: list) -> list:
    """마지막으로 추가한 영역을 뺀 새 목록을 반환한다 (실행 취소)."""
    # TODO(팀원 1)
    return list(regions)


def clear_regions() -> list:
    """모든 수동 영역을 지운다 (초기화)."""
    return []
