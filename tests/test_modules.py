"""
PrivacyGuard 모듈 테스트 (담당: 팀원 2)

실행: python -m pytest -q
샘플 얼굴 이미지는 examples/astronaut.png (NASA 공개 사진, 퍼블릭 도메인)를 사용한다.
"""

import io
import zipfile
from pathlib import Path

import cv2
import numpy as np
import pytest
from PIL import Image

from modules import face_detection, file_manager, image_processing, manual_masking

SAMPLE = Path(__file__).resolve().parent.parent / "examples" / "astronaut.png"


@pytest.fixture(scope="module")
def face_image():
    image = cv2.imread(str(SAMPLE))
    assert image is not None, "examples/astronaut.png 가 필요합니다."
    return image


# ---------------- 얼굴 탐지 (팀원 1) ----------------

def test_detects_single_face(face_image):
    assert len(face_detection.detect_faces(face_image)) == 1


def test_detects_multiple_faces(face_image):
    two_people = np.hstack([face_image, face_image])
    assert len(face_detection.detect_faces(two_people)) == 2


def test_no_face_returns_empty():
    blank = np.full((400, 600, 3), 255, np.uint8)
    assert face_detection.detect_faces(blank) == []


def test_large_image_boxes_are_in_original_scale(face_image):
    """큰 이미지는 축소해서 탐지하므로, 결과 좌표가 원본 크기로 복원되는지 확인한다."""
    small_x, small_y, small_w, _ = face_detection.detect_faces(face_image)[0]
    big = cv2.resize(face_image, None, fx=4, fy=4)  # 2048px -> 탐지 시 1280px로 축소됨
    x, y, w, h = max(face_detection.detect_faces(big), key=lambda box: box[2])
    assert abs(x - small_x * 4) < 40 and abs(y - small_y * 4) < 40
    assert abs(w - small_w * 4) < 60


def test_expand_box_stays_inside_image():
    x, y, w, h = face_detection.expand_box((5, 5, 50, 50), 50, (100, 100, 3))
    assert (x, y) == (0, 0) and x + w <= 100 and y + h <= 100
    assert face_detection.expand_box((20, 20, 10, 10), 0, (100, 100, 3)) == (20, 20, 10, 10)


def test_draw_boxes_does_not_modify_original(face_image):
    before = face_image.copy()
    preview = face_detection.draw_boxes(face_image, [(10, 10, 50, 50)])
    assert np.array_equal(face_image, before)
    assert not np.array_equal(preview, before)


# ---------------- 보호 처리 (팀원 1) ----------------

@pytest.mark.parametrize("method", list(image_processing.METHOD_LABELS))
def test_each_method_changes_only_the_box(face_image, method):
    box = (100, 100, 120, 120)
    result = image_processing.apply_protection(face_image, [box], method, 8)
    x, y, w, h = box
    assert result.shape == face_image.shape
    assert not np.array_equal(result[y:y + h, x:x + w], face_image[y:y + h, x:x + w])
    outside = np.ones(face_image.shape[:2], bool)
    outside[y:y + h, x:x + w] = False
    assert np.array_equal(result[outside], face_image[outside])


def test_black_mask_is_black(face_image):
    result = image_processing.apply_protection(face_image, [(0, 0, 30, 30)], image_processing.METHOD_BLACK)
    assert result[:30, :30].max() == 0


def test_stronger_blur_removes_more_detail(face_image):
    box = (150, 50, 150, 150)
    weak = image_processing.apply_protection(face_image, [box], image_processing.METHOD_BLUR, 2)
    strong = image_processing.apply_protection(face_image, [box], image_processing.METHOD_BLUR, 10)
    region = (slice(50, 200), slice(150, 300))
    assert strong[region].std() < weak[region].std()


def test_original_not_modified_and_bad_boxes_ignored(face_image):
    before = face_image.copy()
    image_processing.apply_protection(face_image, [(-50, -50, 10, 10), (600, 600, 50, 50)],
                                      image_processing.METHOD_MOSAIC, 5)
    assert np.array_equal(face_image, before)


def test_unknown_method_raises(face_image):
    with pytest.raises(ValueError):
        image_processing.apply_protection(face_image, [], "unknown")


# ---------------- 수동 영역 (팀원 1) ----------------

def test_manual_region_add_undo_clear():
    shape = (100, 200, 3)
    regions, added = manual_masking.add_region([], (10, 10, 20, 20), shape)
    assert added and regions == [(10, 10, 20, 20)]
    regions, added = manual_masking.add_region(regions, (10, 10, 20, 20), shape)
    assert not added and len(regions) == 1          # 중복 방지
    regions, _ = manual_masking.add_region(regions, (190, 90, 50, 50), shape)
    assert regions[-1] == (190, 90, 10, 10)          # 이미지 밖은 잘림
    assert manual_masking.undo_last_region(regions) == [(10, 10, 20, 20)]
    assert manual_masking.undo_last_region([]) == []
    assert manual_masking.clear_regions() == []


def test_manual_region_outside_image_rejected():
    _, added = manual_masking.add_region([], (500, 500, 10, 10), (100, 100, 3))
    assert not added


# ---------------- 파일 처리 (팀원 2) ----------------

def _to_bytes(image_bgr, fmt, **kwargs):
    buffer = io.BytesIO()
    Image.fromarray(cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)).save(buffer, format=fmt, **kwargs)
    return buffer.getvalue()


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP"])
def test_load_supported_formats(face_image, fmt):
    loaded = file_manager.load_image(_to_bytes(face_image, fmt))
    assert loaded.shape == face_image.shape


def test_load_grayscale_and_alpha():
    gray = io.BytesIO()
    Image.new("L", (40, 30), 128).save(gray, format="PNG")
    rgba = io.BytesIO()
    Image.new("RGBA", (40, 30), (0, 0, 255, 100)).save(rgba, format="PNG")
    assert file_manager.load_image(gray.getvalue()).shape == (30, 40, 3)
    assert file_manager.load_image(rgba.getvalue()).shape == (30, 40, 3)


@pytest.mark.parametrize("data", [b"", b"not an image", b"\x89PNG\r\n\x1a\n" + b"\x00" * 50])
def test_corrupted_file_raises(data):
    with pytest.raises(file_manager.ImageLoadError):
        file_manager.load_image(data)


def test_truncated_jpeg_raises(face_image):
    data = _to_bytes(face_image, "JPEG")
    with pytest.raises(file_manager.ImageLoadError):
        file_manager.load_image(data[: len(data) // 3])


def test_exif_removed_and_resolution_kept(face_image):
    exif = Image.Exif()
    exif[0x010F] = "SecretCamera"  # Make
    original = _to_bytes(face_image, "JPEG", exif=exif)
    assert Image.open(io.BytesIO(original)).getexif()

    output = file_manager.encode_image(file_manager.load_image(original), "jpg")
    saved = Image.open(io.BytesIO(output))
    assert saved.size == (face_image.shape[1], face_image.shape[0])
    assert not saved.getexif()
    assert b"SecretCamera" not in output


def test_exif_orientation_applied():
    exif = Image.Exif()
    exif[0x0112] = 6  # 90도 회전된 사진
    buffer = io.BytesIO()
    Image.new("RGB", (80, 40)).save(buffer, format="JPEG", exif=exif)
    assert file_manager.load_image(buffer.getvalue()).shape[:2] == (80, 40)


def test_output_filename_never_overwrites_original():
    assert file_manager.make_output_filename("photo.JPG") == "photo_protected.jpg"
    assert file_manager.make_output_filename("a.b.webp") == "a.b_protected.webp"


def test_zip_contains_all_files_with_unique_names():
    data = file_manager.build_zip([("a.png", b"1"), ("a.png", b"2"), ("b.jpg", b"3")])
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        assert archive.namelist() == ["a.png", "a(2).png", "b.jpg"]
        assert archive.read("a(2).png") == b"2"
