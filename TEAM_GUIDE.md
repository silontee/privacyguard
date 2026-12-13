# PrivacyGuard 팀 협업 가이드

이 문서는 3인 팀이 GitHub로 PrivacyGuard를 함께 개발하기 위한 안내서입니다.
각자 맡은 파일만 수정하면 다른 팀원 코드와 충돌하지 않도록 모듈을 나눠 두었습니다.

---

## 1. 팀원별 담당 기능과 파일

| 역할 | 담당 기능 | 담당 파일 |
|---|---|---|
| 팀장 (silontee) | 전체 구조 설계, Streamlit 메인 화면, 디자인, 기능 통합, Merge | `app.py`, `utils/helpers.py`, `assets/style.css`, `.streamlit/config.toml`, `start.bat`, `requirements.txt`, `TEAM_GUIDE.md` |
| 팀원 1 (appleicon777) | 얼굴 자동 탐지, 탐지 민감도, 얼굴 영역 여백, 모자이크·블러·검은색 마스킹, 수동 영역 지정 | `modules/face_detection.py`, `modules/image_processing.py`, `modules/manual_masking.py` |
| 팀원 2 (chaeunshin) | 파일 업로드/다운로드, EXIF 제거, ZIP 압축, 테스트, README | `modules/file_manager.py`, `tests/`, `README.md`, `docs/screenshots/` |

### 모듈 사이의 약속 (함수 이름과 입출력)

app.py는 아래 함수들을 호출합니다. **함수 이름, 인자, 반환 형식은 바꾸지 마세요.**
내부 구현은 자유롭게 바꿔도 됩니다. 이름을 바꿔야 하면 팀장과 먼저 상의합니다.

| 파일 | 함수/상수 | 입력 → 출력 |
|---|---|---|
| face_detection.py | `detect_faces(image_bgr, sensitivity)` | BGR 이미지, 1~10 → `[(x, y, w, h), ...]` |
| | `expand_box(box, margin_percent, image_shape)` | 박스, 여백% → 넓힌 박스 |
| | `draw_boxes(image_bgr, boxes, color)` | → 사각형을 그린 복사본 |
| | `SENSITIVITY_MIN / MAX / DEFAULT` | 슬라이더 범위 |
| image_processing.py | `apply_protection(image_bgr, boxes, method, strength)` | → 처리된 새 이미지 |
| | `METHOD_MOSAIC / BLUR / BLACK`, `METHOD_LABELS` | 처리 방식 키와 한국어 이름 |
| | `STRENGTH_MIN / MAX / DEFAULT` | 강도 범위 |
| manual_masking.py | `add_region(regions, box, image_shape)` | → `(새 목록, 성공 여부)` |
| | `undo_last_region(regions)`, `clear_regions()` | → 새 목록 |
| file_manager.py | `load_image(bytes)` | → BGR 이미지, 실패 시 `ImageLoadError` |
| | `encode_image(image_bgr, extension)` | → 파일 바이트 (EXIF 없음) |
| | `get_extension(name)`, `make_output_filename(name)` | 확장자, `이름_protected.확장자` |
| | `build_zip([(파일명, 바이트), ...])` | → ZIP 바이트 |
| | `SUPPORTED_EXTENSIONS`, `ImageLoadError` | 업로드 허용 형식, 예외 클래스 |

좌표는 모든 파일에서 **(x, y, w, h)** = (왼쪽, 위, 너비, 높이) 형식으로 통일합니다.
이미지는 OpenCV 기본인 **BGR** 순서의 NumPy 배열입니다. (화면 표시 직전에만 RGB로 바꿈)

---

## 2. 담당별 작업 목록

### 팀장
- [ ] 저장소 생성, 기본 뼈대 커밋, 팀원 2ollaborator 초대
- [ ] `main` 브랜치 보호 설정 (PR로만 병합)
- [ ] 각 팀원 PR 리뷰 후 Merge, 충돌 해결
- [ ] 통합 후 전체 기능 점검 (아래 체크리스트)
- 개선 아이디어: 처리 전/후 슬라이더 비교 뷰, 다크 모드, 이미지별 개별 설정

### 팀원 1 - 얼굴 탐지 (`modules/face_detection.py`)
- [ ] `detect_faces`: 흑백 변환, 히스토그램 평활화, `detectMultiScale` 호출
- [ ] 큰 이미지 축소 후 탐지, 좌표를 원래 크기로 복원
- [ ] 민감도(1~10) → `minNeighbors` 변환 (`sensitivity_to_min_neighbors`)
- [ ] `expand_box`: 여백 적용 + 이미지 밖으로 나가지 않게 자르기
- [ ] `draw_boxes`: 원본을 바꾸지 않고 복사본에 사각형 그리기
- 개선 아이디어: 옆모습 모델(`haarcascade_profileface.xml`) 추가, 겹치는 박스 합치기(NMS)

### 팀원 1 - 보호 처리 (`modules/image_processing.py`, `modules/manual_masking.py`)
- [ ] `pixelate`: 축소(INTER_LINEAR) → 확대(INTER_NEAREST)로 모자이크
- [ ] `gaussian_blur`: 영역 크기에 비례한 홀수 커널, 강도별 세기 조절
- [ ] `black_mask`, `apply_protection`: 원본 복사 후 모든 박스에 적용, 범위 밖 박스 무시
- [ ] `normalize_region`, `add_region`: 이미지 밖 좌표 자르기, 너무 작은 영역/중복 거부
- [ ] `undo_last_region`, `clear_regions`
- 개선 아이디어: 원형(타원) 마스킹, 이모지/스티커 덮기, 영역별로 다른 처리 방식

### 팀원 2 - 파일 처리, 테스트, 문서 (`modules/file_manager.py`, `tests/`, `README.md`)
- [ ] `load_image`: 손상 파일 → `ImageLoadError`, EXIF 회전 적용, 흑백/투명 PNG → RGB
- [ ] `encode_image`: 원본 해상도 유지, EXIF 제거, 확장자별 저장 포맷
- [ ] `make_output_filename`: `_protected` 붙여 원본 덮어쓰기 방지
- [ ] `build_zip`: 메모리에서 ZIP 생성, 같은 이름은 `(2)` 번호 붙이기
- [ ] `tests/test_modules.py` 작성, `python -m pytest -q` 전체 통과
- [ ] README 작성, 실행 화면 캡처해 `docs/screenshots/`에 저장
- 개선 아이디어: 결과 파일 형식 선택(PNG/JPG), JPEG 품질 슬라이더

---

## 3. 기능별 핵심 코드 설명

### 얼굴 탐지 (팀원 1)
```python
gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
gray = cv2.equalizeHist(gray)                      # 조명 차이 완화
faces = load_face_cascade().detectMultiScale(
    gray,
    scaleFactor=1.1,                               # 10%씩 줄여 가며 여러 크기 탐색
    minNeighbors=sensitivity_to_min_neighbors(sensitivity),  # 13 - 민감도
    minSize=(min_side, min_side),                  # 너무 작은 후보 제외
)
```
`lru_cache`로 모델 파일을 한 번만 읽어 재사용합니다.

### 모자이크 / 블러 (팀원 1)
```python
small = cv2.resize(region, (blocks, rows), interpolation=cv2.INTER_LINEAR)   # 축소
mosaic = cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)          # 계단 모양 확대

kernel = int(min(h, w) * strength / 10) | 1      # | 1 → 항상 홀수
blurred = cv2.GaussianBlur(region, (kernel, kernel), 0)
```
`apply_protection`은 `image_bgr.copy()`로 시작하므로 원본이 바뀌지 않습니다.

### 수동 영역 (팀원 1)
리스트를 직접 수정하지 않고 **새 리스트를 반환**하는 순수 함수입니다.
그래서 Streamlit 없이 pytest로 바로 검사할 수 있고, 저장 위치(`st.session_state`)는 app.py가 정합니다.

### 파일 처리 (팀원 2)
```python
with Image.open(io.BytesIO(data)) as pil_image:
    pil_image.load()                               # 실제로 읽어 봐야 손상 여부를 알 수 있음
    pil_image = ImageOps.exif_transpose(pil_image) # 스마트폰 사진 회전 보정
...
Image.fromarray(rgb).save(buffer, format=pil_format)  # 픽셀만으로 새로 저장 → EXIF 제거
```

### 메인 화면 (팀장)
- `@st.cache_data`: 같은 이미지·같은 설정이면 다시 계산하지 않아 슬라이더 조작이 빠릅니다.
- 버튼은 `on_click` 콜백으로 상태를 바꿉니다. 콜백은 화면을 다시 그리기 **전에** 실행되므로 결과가 바로 반영됩니다.
- 강도 슬라이더 두 개는 숨기지 않고 비활성화합니다. Streamlit은 화면에서 사라진 위젯 값을 지우기 때문입니다.

---

## 4. GitHub 협업 방법

### 4.1 처음 한 번 (팀원)
1. 팀장이 보낸 Collaborator 초대 메일을 수락합니다.
2. 본인 PC에 Git 사용자 정보를 **본인 GitHub 계정**으로 설정합니다.
   ```powershell
   git config --global user.name "본인 GitHub 이름"
   git config --global user.email "본인 GitHub 이메일"
   ```
   > 이메일이 GitHub 계정과 다르면 커밋이 본인 기여로 집계되지 않습니다.
3. 저장소를 내려받고 실행해 봅니다.
   ```powershell
   git clone https://github.com/<팀장아이디>/PrivacyGuard.git
   cd PrivacyGuard
   .\start.bat
   ```

### 4.2 브랜치 생성
`main`에서 직접 작업하지 않고, 기능별 브랜치를 만듭니다.
```powershell
git checkout main
git pull origin main
git checkout -b feature/face-detection     # 팀원 1
git checkout -b feature/image-processing   # 팀원 1
git checkout -b feature/file-manager       # 팀원 2
```

### 4.3 작업 → 커밋 → Push
```powershell
git status                                 # 바뀐 파일 확인
git add modules/face_detection.py          # 담당 파일만 add (git add . 지양)
git commit -m "feat: Haar Cascade 얼굴 탐지 구현"
git push -u origin feature/face-detection
```
작은 단위로 여러 번 커밋하는 것이 좋습니다. 사진 파일은 `.gitignore`로 막혀 있으니 개인 사진을 커밋하지 마세요.

### 4.4 커밋 메시지 예시
형식: `종류: 내용` (한국어 가능)

| 종류 | 의미 | 예시 |
|---|---|---|
| feat | 새 기능 | `feat: 얼굴 탐지 민감도 조절 기능 추가` |
| fix | 버그 수정 | `fix: 이미지 경계 밖 박스 처리 오류 수정` |
| refactor | 동작 변화 없는 구조 개선 | `refactor: 모자이크 함수 분리` |
| test | 테스트 | `test: ZIP 중복 파일명 테스트 추가` |
| docs | 문서 | `docs: README 설치 방법 작성` |
| style | 디자인/서식 | `style: 요약 카드 디자인 수정` |
| chore | 설정, 패키지 | `chore: requirements 버전 고정` |

### 4.5 Pull Request 생성
1. Push 후 GitHub 저장소 페이지의 **Compare & pull request** 버튼을 누릅니다.
2. base: `main` ← compare: `feature/...` 인지 확인합니다.
3. 제목과 설명을 작성합니다.
   ```
   제목: [팀원1] 얼굴 자동 탐지 기능 구현

   ## 작업 내용
   - Haar Cascade 얼굴 탐지
   - 민감도, 여백 조절
   ## 테스트
   - python -m pytest -q 통과
   - 단체 사진에서 7명 탐지 확인
   ```
4. Reviewers에 팀장을 지정하고 **Create pull request**를 누릅니다.
5. 리뷰 의견이 오면 같은 브랜치에 수정 커밋을 Push하면 PR에 자동으로 추가됩니다.

참고: https://docs.github.com/ko/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/creating-a-pull-request

### 4.6 팀장의 Merge 방법
1. PR의 **Files changed** 탭에서 변경 내용을 확인하고 의견을 남깁니다.
2. 로컬에서 실행 확인이 필요하면:
   ```powershell
   git fetch origin
   git checkout feature/face-detection
   .\.venv\Scripts\python -m pytest -q
   .\start.bat
   ```
3. 문제가 없으면 PR 페이지에서 **Merge pull request** → **Confirm merge**.
   (커밋 기록을 남기기 위해 기본 *Create a merge commit* 방식을 권장합니다.)
4. 병합 후 다른 팀원은 최신 main을 받아 자기 브랜치에 반영합니다.
   ```powershell
   git checkout main
   git pull origin main
   git checkout feature/내브랜치
   git merge main
   ```
5. **권장 병합 순서**: 팀원 1의 PR → 팀원 2의 PR
   (팀원 2의 테스트가 팀원 1의 기능을 함께 검사하기 때문)

### 4.7 충돌(conflict)이 났을 때
같은 파일의 같은 줄을 두 사람이 고치면 충돌이 납니다. VSCode에서 충돌 파일을 열면
`Accept Current / Accept Incoming / Accept Both` 버튼이 보입니다. 알맞게 고른 뒤:
```powershell
git add 충돌파일
git commit -m "fix: main 병합 충돌 해결"
git push
```

### 4.8 지켜야 할 것
- 다른 팀원의 이름이나 계정으로 커밋하지 않습니다. 각자 본인 계정으로 커밋합니다.
- 담당 파일 외의 파일을 고쳐야 하면 담당자와 먼저 이야기합니다.
- `.venv/`, 개인 사진, 결과 이미지는 커밋하지 않습니다 (`.gitignore` 설정됨).

---

## 5. 최종 제출 전 체크리스트

### 기능
- [ ] `start.bat` 더블클릭으로 실행된다 (새 PC에서도 확인)
- [ ] JPG, PNG, WEBP 업로드, 여러 장 업로드가 된다
- [ ] 단체 사진에서 여러 얼굴이 탐지되고 개수가 표시된다
- [ ] 민감도, 여백 슬라이더가 결과에 바로 반영된다
- [ ] 모자이크 / 블러 / 검은색 세 가지가 모두 동작하고 강도가 반영된다
- [ ] 탐지 사각형 ON/OFF가 동작한다
- [ ] 수동 영역 드래그 추가, 좌표 추가, 실행 취소, 전체 초기화가 동작한다
- [ ] 얼굴 없는 사진에서 안내 메시지가 나온다
- [ ] 손상된 파일을 올리면 오류 안내가 나오고 프로그램이 멈추지 않는다
- [ ] 개별 다운로드, ZIP 다운로드가 된다
- [ ] 다운로드 파일에 사각형이 없고, 해상도가 원본과 같다

### 코드와 저장소
- [ ] `python -m pytest -q` 전체 통과
- [ ] 모든 팀원의 커밋이 본인 계정으로 기록되어 있다 (GitHub Insights → Contributors)
- [ ] 모든 PR이 main에 병합되었다
- [ ] `.venv/`, 개인 사진이 저장소에 없다
- [ ] `requirements.txt` 버전이 실제 설치 버전과 같다

### 문서
- [ ] README의 팀원 이름과 역할이 맞는지 확인했다
- [ ] README 실행 화면 스크린샷이 최신이다
- [ ] 참고 자료 링크가 모두 열린다
- [ ] LICENSE 파일이 있다
