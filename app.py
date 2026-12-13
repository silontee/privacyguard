"""
PrivacyGuard - OpenCV 기반 얼굴 자동 인식 및 개인정보 보호 프로그램
Streamlit 메인 화면 (담당: 팀장)

실행: streamlit run app.py

app.py는 화면 구성과 기능 연결만 담당한다.
실제 기능은 modules/ 폴더의 각 모듈에 있다.
"""

import html
import time
from pathlib import Path

import streamlit as st
from PIL import Image
from streamlit_cropper import st_cropper

from modules import face_detection, file_manager, image_processing, manual_masking
from utils.helpers import format_file_size, read_text, to_rgb

BASE_DIR = Path(__file__).parent

# 사이드바 설정의 기본값. 초기화 버튼을 누르면 이 값으로 돌아간다.
DEFAULT_SETTINGS = {
    "method": image_processing.METHOD_MOSAIC,
    "mosaic_strength": image_processing.STRENGTH_DEFAULT,
    "blur_strength": image_processing.STRENGTH_DEFAULT,
    "sensitivity": face_detection.SENSITIVITY_DEFAULT,
    "margin": 15,
    "show_boxes": True,
}

MIME_TYPES = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}

AUTO_BOX_COLOR = (235, 99, 37)    # BGR 파란색: 자동 탐지 영역
MANUAL_BOX_COLOR = (11, 158, 245)  # BGR 주황색: 수동 지정 영역


# ---------------------------------------------------------------------------
# 처리 함수 (st.cache_data: 같은 입력이면 다시 계산하지 않고 메모리 캐시 사용)
# ---------------------------------------------------------------------------

@st.cache_data(max_entries=64, show_spinner=False)
def decode_image(data: bytes):
    """업로드 바이트 -> BGR 이미지. 손상 파일이면 ImageLoadError."""
    return file_manager.load_image(data)


@st.cache_data(max_entries=64, show_spinner=False)
def process_image(data: bytes, extension: str, method: str, strength: int,
                  sensitivity: int, margin: int, manual_regions: tuple) -> dict:
    """
    이미지 1장에 대해 [얼굴 탐지 -> 여백 적용 -> 보호 처리 -> 인코딩]을 수행한다.
    설정이 바뀌면 입력값이 달라지므로 자동으로 다시 계산된다.
    """
    start = time.perf_counter()
    original = decode_image(data)

    faces = face_detection.detect_faces(original, sensitivity)
    auto_boxes = [face_detection.expand_box(face, margin, original.shape) for face in faces]
    all_boxes = auto_boxes + list(manual_regions)

    result = image_processing.apply_protection(original, all_boxes, method, strength)
    encoded = file_manager.encode_image(result, extension)

    return {
        "result": result,
        "encoded": encoded,
        "auto_boxes": auto_boxes,
        "face_count": len(faces),
        "elapsed": time.perf_counter() - start,
    }


# ---------------------------------------------------------------------------
# 상태 관리
# ---------------------------------------------------------------------------

def init_state():
    """처음 실행할 때 세션 상태(설정값, 수동 영역)를 준비한다."""
    for key, value in DEFAULT_SETTINGS.items():
        st.session_state.setdefault(key, value)
    st.session_state.setdefault("manual_regions", {})  # {file_id: [(x, y, w, h), ...]}


def reset_settings():
    """사이드바 초기화 버튼 콜백."""
    for key, value in DEFAULT_SETTINGS.items():
        st.session_state[key] = value


def get_regions(file_id: str) -> list:
    return st.session_state.manual_regions.get(file_id, [])


def set_regions(file_id: str, regions: list):
    st.session_state.manual_regions[file_id] = regions


def on_add_selected(file_id: str, image_shape: tuple):
    """'선택 영역 추가' 버튼 콜백: 크로퍼에서 드래그한 박스를 목록에 추가."""
    box = st.session_state.get(f"crop_box_{file_id}")
    if not box:
        return
    regions, added = manual_masking.add_region(
        get_regions(file_id), (box["left"], box["top"], box["width"], box["height"]), image_shape)
    set_regions(file_id, regions)
    st.session_state["manual_message"] = None if added else "추가할 수 없는 영역입니다. (중복이거나 너무 작음)"


def on_add_coordinates(file_id: str, image_shape: tuple):
    """'좌표로 추가' 버튼 콜백."""
    box = tuple(st.session_state[f"coord_{k}_{file_id}"] for k in ("x", "y", "w", "h"))
    regions, added = manual_masking.add_region(get_regions(file_id), box, image_shape)
    set_regions(file_id, regions)
    st.session_state["manual_message"] = None if added else "추가할 수 없는 영역입니다. (이미지 범위 밖이거나 중복)"


def on_undo(file_id: str):
    set_regions(file_id, manual_masking.undo_last_region(get_regions(file_id)))


def on_clear(file_id: str):
    set_regions(file_id, manual_masking.clear_regions())


# ---------------------------------------------------------------------------
# 화면 구성 요소
# ---------------------------------------------------------------------------

LOGO_SVG = """
<svg width="44" height="44" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M12 2 4 5v6c0 5 3.4 9.4 8 11 4.6-1.6 8-6 8-11V5l-8-3Z" fill="#1E3A8A"/>
  <path d="M12 7.5a2.6 2.6 0 1 1 0 5.2 2.6 2.6 0 0 1 0-5.2Zm-4.3 9c.6-2 2.3-3.2 4.3-3.2s3.7 1.2 4.3 3.2"
        stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>
</svg>
"""


def render_header():
    st.markdown(
        f"""
        <div class="pg-header">
          <div class="pg-logo">{LOGO_SVG}</div>
          <div>
            <div class="pg-title">PrivacyGuard</div>
            <div class="pg-subtitle">개인정보 보호를 위한 이미지 자동 비식별화 서비스 ·
            사진 속 얼굴을 자동으로 찾아 모자이크, 블러, 마스킹으로 보호합니다.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar():
    with st.sidebar:
        st.markdown('<div class="pg-side-title">처리 설정</div>', unsafe_allow_html=True)

        st.radio(
            "처리 방식",
            options=list(image_processing.METHOD_LABELS),
            format_func=image_processing.METHOD_LABELS.get,
            key="method",
        )

        # 두 슬라이더를 항상 그려야 값이 유지된다.
        # (Streamlit은 화면에서 사라진 위젯의 값을 지우기 때문에, 숨기는 대신 비활성화한다)
        method = st.session_state.method
        st.slider("모자이크 강도", image_processing.STRENGTH_MIN, image_processing.STRENGTH_MAX,
                  key="mosaic_strength", disabled=method != image_processing.METHOD_MOSAIC,
                  help="높을수록 모자이크 칸이 커집니다.")
        st.slider("블러 강도", image_processing.STRENGTH_MIN, image_processing.STRENGTH_MAX,
                  key="blur_strength", disabled=method != image_processing.METHOD_BLUR,
                  help="높을수록 더 강하게 흐려집니다.")
        if method == image_processing.METHOD_BLACK:
            st.caption("검은색 마스킹은 영역을 완전히 덮으므로 강도 설정이 없습니다.")

        st.divider()
        st.markdown('<div class="pg-side-title">얼굴 탐지</div>', unsafe_allow_html=True)
        st.slider("탐지 민감도", face_detection.SENSITIVITY_MIN, face_detection.SENSITIVITY_MAX,
                  key="sensitivity", help="높이면 더 많은 얼굴을 찾지만 잘못된 탐지가 늘 수 있습니다.")
        st.slider("얼굴 영역 여백 (%)", 0, 50, step=5, key="margin",
                  help="탐지된 얼굴 박스를 넓혀 머리카락과 귀까지 가립니다.")
        st.toggle("탐지 영역 사각형 표시", key="show_boxes",
                  help="화면 미리보기에만 표시되며, 다운로드 파일에는 포함되지 않습니다.")

        st.divider()
        st.button("설정 초기화", on_click=reset_settings, width="stretch")


def render_metrics(image_count: int, face_count: int, manual_count: int, elapsed: float):
    cards = [
        ("업로드 이미지", f"{image_count}", "장"),
        ("탐지된 얼굴", f"{face_count}", "개"),
        ("수동 지정 영역", f"{manual_count}", "개"),
        ("처리 시간", f"{elapsed:.2f}", "초"),
    ]
    html = "".join(
        f'<div class="pg-metric"><div class="pg-metric-label">{label}</div>'
        f'<div class="pg-metric-value">{value}<span>{unit}</span></div></div>'
        for label, value, unit in cards
    )
    st.markdown(f'<div class="pg-metrics">{html}</div>', unsafe_allow_html=True)


def render_section_title(title: str, description: str = ""):
    desc = f'<div class="pg-section-desc">{description}</div>' if description else ""
    st.markdown(f'<div class="pg-section-title">{title}</div>{desc}', unsafe_allow_html=True)


def render_footer():
    st.markdown(
        """
        <div class="pg-notice">
          <b>안내</b><br>
          · 모든 이미지는 이 컴퓨터(로컬 환경)에서만 처리되며 외부 서버로 전송되거나 디스크에 저장되지 않습니다.<br>
          · 자동 탐지는 옆모습, 가려진 얼굴, 작은 얼굴 등을 놓칠 수 있습니다. 저장하기 전에 반드시 결과를 직접 확인하세요.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state():
    st.markdown(
        """
        <div class="pg-empty">
          <div class="pg-empty-title">이미지를 업로드해 시작하세요</div>
          <div class="pg-steps">
            <div><span>1</span>사진 업로드 (JPG, PNG, WEBP · 여러 장 가능)</div>
            <div><span>2</span>왼쪽에서 처리 방식과 강도 선택</div>
            <div><span>3</span>놓친 영역은 수동으로 지정</div>
            <div><span>4</span>결과 확인 후 다운로드</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_upload_list(images: list):
    """업로드 이미지 미리보기와 파일 정보(파일명, 해상도, 크기)."""
    with st.expander(f"업로드한 이미지 {len(images)}장", expanded=len(images) <= 4):
        columns = st.columns(4)
        for index, item in enumerate(images):
            height, width = item["original"].shape[:2]
            with columns[index % 4]:
                st.image(to_rgb(item["original"]), width="stretch")
                st.markdown(
                    f'<div class="pg-file"><b>{html.escape(item["name"])}</b><br>'
                    f'{width} × {height}px · {format_file_size(item["size"])}</div>',
                    unsafe_allow_html=True,
                )


def render_comparison(item: dict, output: dict, method_label: str):
    render_section_title("결과 비교", "왼쪽은 원본, 오른쪽은 보호 처리된 결과입니다.")
    left, right = st.columns(2, gap="medium")

    with left:
        with st.container(border=True):
            st.markdown('<span class="pg-badge pg-badge-gray">원본</span>', unsafe_allow_html=True)
            st.image(to_rgb(item["original"]), width="stretch")

    preview = output["result"]
    if st.session_state.show_boxes:
        preview = face_detection.draw_boxes(preview, output["auto_boxes"], AUTO_BOX_COLOR)
        preview = face_detection.draw_boxes(preview, get_regions(item["id"]), MANUAL_BOX_COLOR)

    with right:
        with st.container(border=True):
            st.markdown(f'<span class="pg-badge">처리 결과 · {method_label}</span>', unsafe_allow_html=True)
            st.image(to_rgb(preview), width="stretch")

    st.markdown(
        f'<div class="pg-result-info">탐지된 얼굴 <b>{output["face_count"]}개</b> · '
        f'수동 영역 <b>{len(get_regions(item["id"]))}개</b> · '
        f'처리 방식 <b>{method_label}</b> · 처리 시간 <b>{output["elapsed"]:.3f}초</b>'
        + (' · <span class="pg-legend-auto">■</span> 자동 탐지 <span class="pg-legend-manual">■</span> 수동 지정'
           if st.session_state.show_boxes else "")
        + "</div>",
        unsafe_allow_html=True,
    )

    if output["face_count"] == 0:
        st.info("이 이미지에서 얼굴이 탐지되지 않았습니다. 왼쪽에서 탐지 민감도를 높이거나, "
                "아래 수동 영역 지정으로 직접 가릴 수 있습니다.")


def render_manual_masking(item: dict):
    render_section_title(
        "수동 영역 지정",
        "자동으로 찾지 못한 얼굴이나 전화번호, 차량번호, 이름표 등을 직접 가립니다. "
        "이미지 위의 파란 사각형을 드래그해 위치와 크기를 맞춘 뒤 '선택 영역 추가'를 누르세요.",
    )
    file_id = item["id"]
    shape = item["original"].shape
    img_h, img_w = shape[:2]

    with st.container(border=True):
        canvas_col, control_col = st.columns([3, 2], gap="large")

        with canvas_col:
            box = st_cropper(
                Image.fromarray(to_rgb(item["original"])),
                realtime_update=True,
                box_color="#2563EB",
                return_type="box",
                key=f"cropper_{file_id}",
            )
            # 버튼 콜백에서 읽을 수 있도록 현재 박스를 저장
            st.session_state[f"crop_box_{file_id}"] = box

        with control_col:
            st.markdown(
                f'<div class="pg-box-info">현재 선택 영역<br>'
                f'<b>x {box["left"]}, y {box["top"]}, {box["width"]} × {box["height"]}px</b></div>',
                unsafe_allow_html=True,
            )
            st.button("선택 영역 추가", type="primary", width="stretch",
                      on_click=on_add_selected, args=(file_id, shape), key=f"add_{file_id}")
            undo_col, clear_col = st.columns(2)
            regions = get_regions(file_id)
            undo_col.button("실행 취소", width="stretch", disabled=not regions,
                            on_click=on_undo, args=(file_id,), key=f"undo_{file_id}")
            clear_col.button("전체 초기화", width="stretch", disabled=not regions,
                             on_click=on_clear, args=(file_id,), key=f"clear_{file_id}")

            if st.session_state.get("manual_message"):
                st.warning(st.session_state.pop("manual_message"))

            with st.expander("좌표로 직접 입력"):
                c1, c2 = st.columns(2)
                c1.number_input("X (왼쪽)", 0, img_w - 1, 0, key=f"coord_x_{file_id}")
                c2.number_input("Y (위쪽)", 0, img_h - 1, 0, key=f"coord_y_{file_id}")
                c1.number_input("너비", 1, img_w, min(100, img_w), key=f"coord_w_{file_id}")
                c2.number_input("높이", 1, img_h, min(100, img_h), key=f"coord_h_{file_id}")
                st.button("좌표로 추가", width="stretch", on_click=on_add_coordinates,
                          args=(file_id, shape), key=f"add_coord_{file_id}")

            if regions:
                st.markdown("**지정된 영역**")
                for number, (x, y, w, h) in enumerate(regions, start=1):
                    st.markdown(f'<div class="pg-region">{number}. x {x}, y {y} · {w} × {h}px</div>',
                                unsafe_allow_html=True)
            else:
                st.caption("아직 지정된 영역이 없습니다.")


def render_downloads(images: list, outputs: dict):
    render_section_title("결과 다운로드",
                         "원본 해상도로 저장되며, 탐지 사각형과 EXIF 메타데이터는 포함되지 않습니다. "
                         "원본 파일은 변경되지 않습니다.")
    with st.container(border=True):
        files = []
        for item in images:
            output = outputs[item["id"]]
            out_name = file_manager.make_output_filename(item["name"])
            files.append((out_name, output["encoded"]))

            name_col, button_col = st.columns([4, 1], vertical_alignment="center")
            name_col.markdown(f'<div class="pg-file"><b>{html.escape(out_name)}</b> · '
                              f'{format_file_size(len(output["encoded"]))}</div>', unsafe_allow_html=True)
            button_col.download_button(
                "다운로드", data=output["encoded"], file_name=out_name,
                mime=MIME_TYPES[item["extension"]], key=f"download_{item['id']}", width="stretch",
            )

        if len(files) > 1:
            st.download_button(
                f"전체 {len(files)}장 ZIP으로 다운로드", data=file_manager.build_zip(files),
                file_name="PrivacyGuard_results.zip", mime="application/zip",
                type="primary", width="stretch", key="download_zip",
            )


# ---------------------------------------------------------------------------
# 메인
# ---------------------------------------------------------------------------

def load_uploads(uploaded_files) -> list:
    """업로드 파일을 읽어 정상 이미지 목록을 만든다. 손상 파일은 오류 메시지만 표시."""
    images = []
    for uploaded in uploaded_files:
        data = uploaded.getvalue()
        try:
            original = decode_image(data)
        except file_manager.ImageLoadError as error:
            st.error(f"'{uploaded.name}' 파일을 열 수 없습니다. {error}")
            continue
        images.append({
            "id": uploaded.file_id,
            "name": uploaded.name,
            "size": len(data),
            "data": data,
            "extension": file_manager.get_extension(uploaded.name),
            "original": original,
        })
    return images


def main():
    st.set_page_config(page_title="PrivacyGuard", page_icon=":material/shield_person:", layout="wide")
    st.markdown(f"<style>{read_text(BASE_DIR / 'assets' / 'style.css')}</style>", unsafe_allow_html=True)
    init_state()

    render_header()
    render_sidebar()

    uploaded_files = st.file_uploader(
        "이미지 업로드",
        type=file_manager.SUPPORTED_EXTENSIONS,
        accept_multiple_files=True,
        help="JPG, JPEG, PNG, WEBP 형식을 지원합니다. 여러 장을 한 번에 올릴 수 있습니다.",
    )

    images = load_uploads(uploaded_files or [])
    if not images:
        render_empty_state()
        render_footer()
        return

    method = st.session_state.method
    strength = (st.session_state.blur_strength if method == image_processing.METHOD_BLUR
                else st.session_state.mosaic_strength)
    method_label = image_processing.METHOD_LABELS[method]

    outputs = {}
    with st.spinner("이미지를 처리하는 중입니다..."):
        for item in images:
            outputs[item["id"]] = process_image(
                item["data"], item["extension"], method, strength,
                st.session_state.sensitivity, st.session_state.margin,
                tuple(get_regions(item["id"])),
            )

    render_metrics(
        image_count=len(images),
        face_count=sum(o["face_count"] for o in outputs.values()),
        manual_count=sum(len(get_regions(i["id"])) for i in images),
        elapsed=sum(o["elapsed"] for o in outputs.values()),
    )
    render_upload_list(images)

    selected = images[0]
    if len(images) > 1:
        index = st.selectbox("비교할 이미지 선택", range(len(images)), format_func=lambda i: images[i]["name"])
        selected = images[index]

    render_comparison(selected, outputs[selected["id"]], method_label)
    render_manual_masking(selected)
    render_downloads(images, outputs)
    render_footer()


if __name__ == "__main__":
    main()
