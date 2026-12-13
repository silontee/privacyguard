# PrivacyGuard

**OpenCV 기반 얼굴 자동 인식 및 개인정보 보호 프로그램**

사진을 올리면 얼굴을 자동으로 찾아 모자이크·블러·검은색 마스킹으로 가려 주는 로컬 웹 애플리케이션입니다.
모든 처리는 사용자 컴퓨터 안에서만 이루어지며, 외부 서버나 유료 API, 별도 모델 학습을 사용하지 않습니다.

![메인 화면](docs/screenshots/02_result.png)

---

## 1. 프로젝트 개요

| 항목 | 내용 |
|---|---|
| 프로젝트명 | PrivacyGuard |
| 한글명 | OpenCV 기반 얼굴 자동 인식 및 개인정보 보호 프로그램 |
| 형태 | Streamlit 웹 애플리케이션 (로컬 실행) |
| 실행 환경 | Windows 10/11, Python 3.11, VSCode |
| 핵심 라이브러리 | OpenCV (Haar Cascade), Streamlit, NumPy, Pillow |
| 라이선스 | MIT License |

## 2. 개발 배경 및 목적

SNS, 블로그, 중고거래, 과제 보고서 등에 사진을 올릴 때 의도치 않게 다른 사람의 얼굴이나
전화번호, 차량번호 같은 개인정보가 함께 노출되는 경우가 많습니다.
사진 편집 프로그램으로 하나하나 가리는 작업은 번거롭고, 온라인 서비스에 사진을 올리면
그 자체가 또 다른 개인정보 유출 위험이 됩니다.

PrivacyGuard는 다음을 목표로 합니다.

- **자동화**: 얼굴을 자동으로 탐지해 한 번에 가린다.
- **로컬 처리**: 사진이 외부로 나가지 않고 디스크에도 저장되지 않는다.
- **보완 가능성**: 자동 탐지가 놓친 부분은 사용자가 직접 지정해 가린다.
- **오픈소스 활용**: 검증된 오픈소스 라이브러리를 조합해 학부 수준에서 이해 가능한 구조로 구현한다.

## 3. 주요 기능

| 기능 | 설명 |
|---|---|
| 이미지 업로드 | JPG, JPEG, PNG, WEBP / 여러 장 동시 업로드 / 미리보기 / 파일명·해상도·크기 표시 |
| 얼굴 자동 탐지 | OpenCV 기본 Haar Cascade 모델로 여러 얼굴 동시 탐지, 탐지 개수 표시 |
| 탐지 설정 | 민감도(1~10), 얼굴 영역 여백(0~50%), 탐지 사각형 표시 ON/OFF |
| 보호 처리 3종 | 모자이크(Pixelation), 가우시안 블러, 검은색 마스킹 + 강도 슬라이더 |
| 수동 영역 지정 | 이미지 위에서 사각형을 드래그해 지정, 좌표 직접 입력, 실행 취소, 전체 초기화 |
| 결과 비교 | 원본/결과 좌우 비교, 탐지 얼굴 수·처리 시간·처리 방식 표시 |
| 결과 다운로드 | 개별 다운로드, 여러 장은 ZIP 일괄 다운로드 |
| 안전한 저장 | 원본 해상도 유지, EXIF 메타데이터 제거, 탐지 사각형 미포함, 원본 파일 덮어쓰기 없음 (`_protected` 접미사) |
| 예외 처리 | 손상된 파일 안내, 얼굴 없는 사진 안내, 흑백/투명 PNG, 스마트폰 회전 정보(EXIF Orientation) 처리 |

설정을 바꾸면 결과가 즉시 다시 계산되어 반영됩니다.

## 4. 실행 화면

| 화면 | 이미지 |
|---|---|
| 시작 화면 | ![시작 화면](docs/screenshots/01_main.png) |
| 모자이크 결과 (자동 탐지 사각형 표시) | ![모자이크](docs/screenshots/02_result.png) |
| 가우시안 블러 | ![블러](docs/screenshots/03_blur.png) |
| 검은색 마스킹 | ![검은색](docs/screenshots/04_black.png) |
| 수동 영역 지정 | ![수동 지정](docs/screenshots/05_manual.png) |
| 다중 이미지 + 손상 파일 안내 + ZIP 다운로드 | ![다중](docs/screenshots/06_multi.png) |

> 스크린샷은 `docs/screenshots/` 폴더에 있습니다. 화면을 바꾼 뒤 다시 캡처하려면
> 앱을 실행하고 Windows `Win + Shift + S`로 캡처해 같은 이름으로 덮어쓰면 됩니다.

데모에 사용한 사진은 모두 NASA가 촬영한 **퍼블릭 도메인** 이미지입니다 (출처는 13장 참고).

## 5. 사용 기술 및 패키지 버전

Python 3.11.9 환경에서 설치·실행을 검증한 버전입니다 (`requirements.txt`).

| 패키지 | 버전 | 용도 |
|---|---|---|
| Python | 3.11 | 실행 환경 |
| streamlit | 1.68.0 | 웹 UI |
| opencv-python-headless | 4.14.0.94 | 얼굴 탐지(Haar Cascade), 모자이크·블러 처리 |
| numpy | 2.4.6 | 이미지 배열 처리 |
| pillow | 13.0.0 | 이미지 열기/저장, EXIF 회전 처리 및 제거 |
| streamlit-cropper | 0.3.1 | 이미지 위 드래그로 사각형 영역 지정 |
| pytest | 9.2.0 | 단위 테스트 |

> **참고**: OpenCV 5.x 패키지에는 `cv2.data.haarcascades` 모델 파일이 포함되어 있지 않아
> 4.x 버전으로 고정했습니다.

## 6. 설치 방법

### 방법 1. start.bat (가장 간단)

1. [Python 3.11](https://www.python.org/downloads/release/python-3119/)을 설치합니다. (설치 시 *Add python.exe to PATH* 체크)
2. 프로젝트 폴더에서 `start.bat`을 더블클릭합니다.
3. 처음 실행할 때만 가상환경(`.venv`)을 만들고 패키지를 설치합니다 (몇 분 소요).

### 방법 2. 직접 설치 (VSCode 터미널)

```powershell
git clone <저장소 주소>
cd PrivacyGuard
py -3.11 -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements.txt
```

## 7. 실행 방법

```powershell
.\.venv\Scripts\activate
streamlit run app.py
```

브라우저에서 `http://localhost:8501`이 열립니다. (`start.bat`을 쓰면 이 과정이 자동입니다.)

### 사용 순서

1. 이미지 업로드 영역에 사진을 끌어다 놓습니다 (여러 장 가능).
2. 왼쪽 사이드바에서 처리 방식과 강도, 탐지 민감도, 여백을 조절합니다.
3. 결과 비교 영역에서 놓친 얼굴이 없는지 확인합니다.
4. 놓친 부분은 **수동 영역 지정**에서 파란 사각형을 드래그해 맞추고 `선택 영역 추가`를 누릅니다.
5. `다운로드` 또는 `ZIP으로 다운로드`로 결과를 저장합니다.

### 테스트 실행

```powershell
python -m pytest -q
```

## 8. 프로젝트 디렉토리 구조

```
PrivacyGuard/
├── app.py                    # Streamlit 메인 화면, 기능 통합 (팀장)
├── modules/
│   ├── __init__.py
│   ├── face_detection.py     # 얼굴 탐지, 민감도, 여백 (팀원 1)
│   ├── image_processing.py   # 모자이크/블러/검은색 처리 (팀원 1)
│   ├── manual_masking.py     # 수동 영역 추가/실행 취소/초기화 (팀원 1)
│   └── file_manager.py       # 이미지 읽기/저장, EXIF 제거, ZIP (팀원 2)
├── utils/
│   ├── __init__.py
│   └── helpers.py            # 파일 크기 표시 등 공통 함수 (팀장)
├── assets/style.css          # 화면 디자인 (팀장)
├── .streamlit/config.toml    # 테마 색상, 로컬 접속 제한, 업로드 용량
├── examples/                 # 퍼블릭 도메인 예제 이미지
├── docs/screenshots/         # README 실행 화면
├── tests/                    # pytest 테스트 (팀원 2)
├── requirements.txt
├── start.bat                 # Windows 원클릭 실행
├── README.md
├── TEAM_GUIDE.md             # 팀 협업 가이드
├── .gitignore
└── LICENSE
```

### 처리 흐름

```
업로드(bytes) ─▶ file_manager.load_image ─▶ face_detection.detect_faces
                                                │
                                   face_detection.expand_box (여백)
                                                │
                     manual_masking (사용자 지정 영역) ─┤
                                                ▼
                               image_processing.apply_protection
                                                │
                       file_manager.encode_image (EXIF 제거) ─▶ 다운로드 / ZIP
```

## 9. 핵심 알고리즘 설명

### 9.1 Haar Cascade 얼굴 탐지 (Viola-Jones, 2001)

- **Haar-like 특징**: 눈 부위는 볼보다 어둡고, 콧등은 양옆보다 밝다는 식의 명암 차이를
  흑백 사각형 패턴으로 계산합니다. 적분 영상(Integral Image)을 쓰면 사각형 합을 상수 시간에 구할 수 있습니다.
- **AdaBoost**: 수많은 특징 중 얼굴 판별에 유용한 것만 골라 약한 분류기들을 조합합니다.
- **Cascade(단계적 분류)**: 앞 단계에서 얼굴이 아닌 영역을 빠르게 걸러 내고, 남은 후보만 다음 단계에서 정밀하게 검사합니다. 그래서 CPU에서도 빠릅니다.
- **detectMultiScale**: 이미지를 `scaleFactor=1.1`배씩 줄여 가며 같은 창 크기로 훑어서 크기가 다른 얼굴을 찾습니다.
  `minNeighbors`는 겹친 후보가 몇 개 이상이어야 얼굴로 인정할지 정하는 값입니다.

이 프로젝트의 탐지 순서 (`modules/face_detection.py`):

1. 긴 변이 1280px보다 크면 축소 (속도 향상), 결과 좌표는 원래 크기로 복원
2. 흑백 변환 + 히스토그램 평활화 (`equalizeHist`)로 조명 차이 완화
3. `minNeighbors = 13 - 민감도` → 민감도 1은 12(엄격), 민감도 10은 3(많이 찾음)
4. 짧은 변의 3% 미만인 작은 후보는 제외 (오탐 감소)
5. 여백(%)만큼 박스를 넓혀 머리카락·귀까지 가림, 이미지 밖으로 나가지 않게 자름

### 9.2 모자이크 (Pixelation)

얼굴 영역을 가로 `22 - 2×강도`칸(최소 2칸)으로 축소(`INTER_LINEAR`)한 뒤
원래 크기로 확대(`INTER_NEAREST`)합니다. 한 칸이 하나의 큰 색 블록이 되어 이목구비를 알아볼 수 없게 됩니다.

### 9.3 가우시안 블러

`cv2.GaussianBlur`는 가까운 픽셀일수록 큰 가중치를 주는 정규분포 커널로 주변 픽셀을 평균합니다.
커널 크기를 `영역 짧은 변 × 강도 / 10`(홀수)으로 잡아, 얼굴 크기와 관계없이 비슷한 정도로 흐려지게 했습니다.
강도 7 이상에서는 한 번 더 적용합니다.

### 9.4 검은색 마스킹

영역을 0(검은색)으로 채워 정보를 완전히 제거합니다. 복원 가능성이 가장 낮은 방식입니다.

### 9.5 개인정보 보호 처리

- **EXIF 제거**: 처리된 픽셀 배열로 새 Pillow 이미지를 만들어 저장하므로 GPS 위치, 촬영 기기 등 메타데이터가 남지 않습니다.
- **디스크 미저장**: 업로드, 처리, ZIP 생성을 모두 메모리(`BytesIO`)에서 처리합니다.
- **로컬 전용 접속**: `.streamlit/config.toml`의 `server.address = "localhost"`로 같은 네트워크의 다른 기기에서 접속할 수 없게 했습니다.
- **원본 보존**: 모든 처리 함수는 복사본을 만들어 처리하고, 결과 파일명에는 `_protected`가 붙습니다.

## 10. 테스트 결과

| 구분 | 내용 | 결과 |
|---|---|---|
| 단위 테스트 (pytest) | 탐지 1명/2명/0명, 큰 이미지 좌표 복원, 3가지 처리, 강도, 원본 불변, 수동 영역, JPG/PNG/WEBP/흑백/투명 PNG, 손상 파일 4종, EXIF 제거·회전, 파일명, ZIP | 27개 통과 |
| 브라우저 E2E (Playwright + Chrome) | 실행, 업로드, 탐지, 처리 방식 전환, 슬라이더, 초기화, 사각형 ON/OFF, 드래그 영역 지정, 좌표 입력, 실행 취소, 개별 다운로드(해상도·EXIF 확인), 다중 업로드, 손상 파일, 얼굴 없는 이미지, ZIP | 26개 통과 |
| 설치 | 빈 폴더에서 `start.bat` 최초 실행 (가상환경 생성, 패키지 설치, 실행) | 확인 |

## 11. 팀원별 역할

| 역할 | 이름 | 담당 기능 | 담당 파일 |
|---|---|---|---|
| 팀장 | silontee | 프로젝트 구조 설계, Streamlit 메인 화면, 디자인, 기능 통합 | `app.py`, `utils/helpers.py`, `assets/style.css`, `start.bat`, `TEAM_GUIDE.md` |
| 팀원 1 | appleicon777 | 얼굴 자동 탐지, 탐지 민감도, 여백 조절, 모자이크/블러/검은색 마스킹, 수동 영역 지정 | `modules/face_detection.py`, `modules/image_processing.py`, `modules/manual_masking.py` |
| 팀원 2 | chaeunshin | 업로드/다운로드, ZIP 압축, 테스트, README | `modules/file_manager.py`, `tests/`, `README.md` |

자세한 협업 방법은 [TEAM_GUIDE.md](TEAM_GUIDE.md)를 참고하세요.

## 12. 한계점 및 개선 방향

| 한계점 | 설명 | 개선 방향 |
|---|---|---|
| 옆모습·기울어진 얼굴 미탐지 | 정면 얼굴 모델이라 옆모습은 거의 찾지 못합니다. (`examples/nasa_sts135_crew_profile.jpg` 참고) | `haarcascade_profileface.xml` 추가, OpenCV DNN 얼굴 탐지기(YuNet) 도입 |
| 오탐 | 옷의 로고, 무늬 등을 얼굴로 잘못 찾는 경우가 있습니다. (Expedition 64 사진에서 7명 + 오탐 3개) | 민감도를 낮추거나, 겹치는 박스 정리(NMS), 눈 탐지로 2차 검증 |
| 작은 얼굴, 마스크·선글라스 | 멀리 있거나 가려진 얼굴은 놓칠 수 있습니다. | 수동 영역 지정으로 보완, 딥러닝 탐지기 도입 |
| 텍스트 자동 탐지 없음 | 전화번호, 차량번호는 수동으로만 가릴 수 있습니다. | OCR(Tesseract 등)로 숫자 패턴 자동 탐지 |
| 동영상 미지원 | 이미지 파일만 처리합니다. | 프레임 단위 처리 + 얼굴 추적 |
| 모자이크 복원 위험 | 약한 모자이크·블러는 이론적으로 일부 복원 시도가 가능합니다. | 민감한 사진은 검은색 마스킹 권장 |

## 13. 참고 자료

**OpenCV**
- OpenCV Cascade Classifier 튜토리얼: https://docs.opencv.org/4.x/db/d28/tutorial_cascade_classifier.html
- `cv::CascadeClassifier` / `detectMultiScale` API: https://docs.opencv.org/4.x/d1/de5/classcv_1_1CascadeClassifier.html
- 이미지 필터링 (`GaussianBlur`): https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html
- 기하 변환 (`resize`, 보간법): https://docs.opencv.org/4.x/da/d54/group__imgproc__transform.html
- Haar Cascade 모델 파일: https://github.com/opencv/opencv/tree/4.x/data/haarcascades
- opencv-python-headless (PyPI): https://pypi.org/project/opencv-python-headless/

**논문**
- P. Viola, M. Jones, "Rapid Object Detection using a Boosted Cascade of Simple Features", CVPR 2001. https://doi.org/10.1109/CVPR.2001.990517

**Streamlit**
- `st.file_uploader`: https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader
- `st.download_button`: https://docs.streamlit.io/develop/api-reference/widgets/st.download_button
- `st.cache_data`: https://docs.streamlit.io/develop/api-reference/caching-and-state/st.cache_data
- `st.session_state`: https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state
- streamlit-cropper: https://github.com/turner-anderson/streamlit-cropper , https://pypi.org/project/streamlit-cropper/

**Python / Pillow**
- Pillow `ImageOps.exif_transpose`: https://pillow.readthedocs.io/en/stable/reference/ImageOps.html
- Python `zipfile`: https://docs.python.org/3/library/zipfile.html

**예제 이미지 (모두 NASA, 퍼블릭 도메인)**
- Expedition 64 crew portrait (NASA/Cindy Bush): https://commons.wikimedia.org/wiki/File:Expedition_64_crew_portrait.jpg
- Apollo 11 Crew (NASA): https://commons.wikimedia.org/wiki/File:Apollo_11_Crew.jpg
- STS-135 crew portrait (NASA): https://commons.wikimedia.org/wiki/File:STS-135_crew_portrait.jpg
- astronaut.png (Eileen Collins, NASA, scikit-image 예제 데이터): https://scikit-image.org/docs/stable/api/skimage.data.html

## 14. 라이선스

이 프로젝트는 [MIT License](LICENSE)를 따릅니다. https://opensource.org/license/mit

사용한 주요 오픈소스의 라이선스: OpenCV (Apache 2.0), Streamlit (Apache 2.0), NumPy (BSD-3-Clause),
Pillow (MIT-CMU), streamlit-cropper (MIT), pytest (MIT).
