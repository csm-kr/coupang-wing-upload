# 쿠팡 Wing 상품 등록 Codex 스킬

마진계산기와 랭올 드라이브에서 상품 자료를 모아 판매자 배송 상품을 쿠팡 Open API로 임시저장합니다. 움직이는 상세 이미지는 Wing의 파일 업로드와 미리보기까지 확인합니다. [스킬 폴더](skills/coupang-wing-upload)를 Codex의 `~/.codex/skills/`에 넣고 `$coupang-wing-upload`로 실행합니다.

## 전체 흐름

![쿠팡 Open API 임시저장과 WebP 움직임이 빠졌을 때의 Wing 직접 업로드 흐름](docs/diagrams/wing-draft.svg)

[Archify 다이어그램 원본](docs/diagrams/wing-draft.workflow.json)

### 단계별 도구와 확인값

| 단계 | 처리 방법 | 확인할 내용 |
| --- | --- | --- |
| 처음 연결 | Wing에서 사용자가 로그인하고 Open API 키와 공인 IPv4를 등록합니다. | 쿠팡 Open API로 상품 목록을 조회해 판매자 계정과 접속을 확인합니다. |
| 상품 자료 조회 | Google Sheets API 읽기 권한이 있으면 사용합니다. 그 외에는 지정한 브라우저 탭에서 마진계산기를 확인합니다. | 선택한 상품 행의 노출 상품명, 판매가, 검색어, 실제 공급처 링크를 확인합니다. |
| 제조사·등록값 확인 | 공급처 고시와 1688은 자료를 직접 대조합니다. 카테고리·구매옵션·고시·인증·출고지·반품지는 쿠팡 Open API로 조회합니다. | 실제 공급품의 제조사나 수입자, 확인한 공장 상세 주소의 영문 표기, `매트 블랙`처럼 실제 마감을 반영한 색상명, 배송 설정을 정리합니다. [등록 항목별 기준](skills/coupang-wing-upload/references/registration.md) |
| 랭올 원본 준비 | 랭올 드라이브 API를 사용하는 `raengol pull`과 `raengol publish --json`을 사용합니다. 공개 HTTPS GET으로 원본을 대조합니다. | 대표 썸네일 1장, 추가 이미지, 번호순 상세 WebP만 선택합니다. 대표·추가 이미지 URL은 각각 200자 이내로 확인합니다. |
| 등록안·원본 미리보기 | 로컬에서 `prepare`를 실행하고, 브라우저에서 원본 WebP를 재생합니다. | 시트와 등록안의 값, 이미지 경로·번호, 움직이는 섹션을 확인합니다. |
| 임시저장 | `save-draft`는 쿠팡 Open API로 상품명·SKU 중복과 카테고리 필수값을 확인하고 `requested=false`로 저장합니다. | 상세 이미지는 `IMAGE_NO_SPACE`로 구성합니다. 같은 `sellerProductId`로 `임시저장` 상태를 다시 조회합니다. [쿠팡 상품 생성 규격](https://developers.coupang.com/ko/api/products/product-creation?market=KR) |
| 이미지 검증 | 쿠팡 Open API로 저장된 이미지 주소를 조회하고 공개 HTTPS GET으로 파일을 확인합니다. | 원본과 저장본의 섹션 순서 및 움직이는 프레임을 대조합니다. |
| 움직이는 상세 이미지 반영 | API 저장본에서 움직임이 빠졌으면 Windows에 원본 WebP를 준비하고, 예슬 프로필의 Wing 탭에서 사용자가 같은 임시저장 상품에 직접 올립니다. | `상세설명 → 기본 등록 → 이미지 업로드`에서 번호순으로 올리고, Wing 미리보기에서 재생을 확인한 다음 임시저장합니다. 쿠팡 Open API로 상태와 상품 ID를 재확인합니다. [Wing 상품등록 안내](https://marketplace.coupang.com/mba/listing) |

판매 승인 요청은 사용자가 별도로 지정한 뒤 진행합니다.

### 예슬 탭을 사용할 때 남는 위험

- **브라우저 세션과 정책.** 로그인 만료, 인증, 화면 변경으로 파일 업로드가 중단될 수 있습니다. 예슬 프로필 한 탭에서 사용자가 Wing의 파일 선택·미리보기·임시저장을 조작합니다. 쿠팡 측 자동 처리는 공식 Open API에서 수행합니다. [쿠팡 AI 이용 정책](https://www.coupang.com/np/policies/ai-policy)
- **원본과 Wing 결과의 차이.** 로컬에서 재생되는 WebP도 쿠팡에서 변환될 수 있습니다. Wing 미리보기에서 움직임을 확인할 때까지 완료 상태를 `임시저장 · 재생 확인 대기`로 기록합니다. 파일을 올린 뒤에는 예전 상세 이미지 URL을 담은 API 요청이 새 상세설명을 덮어쓸 수 있으므로, 이후 수정은 최근 저장본을 조회한 뒤 필요한 필드를 바꿉니다.
- **공개 링크의 범위.** 랭올 링크를 공유받은 사람은 공개 대상 파일을 로그인 없이 열 수 있습니다. 선택한 상품 이미지 파일만 발급하고, 해제 전에 저장본이 그 링크를 참조하는지 확인합니다.

## 상품마다 확인할 세 가지

| 항목 | 뜻 | 첫 상품에서 확인한 내용 |
| --- | --- | --- |
| 제조사와 주소 | 실물 제품을 생산한 공장명과 영문 상세 주소 | 도매꾹의 제조사 표기는 `위드기프트 협력사`입니다. 1688 유사 공장 후보 `舒城县赛迷尔儿童用品厂`의 확인된 출발지 표기는 `Lu'an, Anhui, China`입니다. 상세 주소와 실제 공급 관계는 확인이 남아 있습니다. [1688 상품](https://m.1688.com/offer/892851696429.html) |
| 브랜드 | Wing에서 선택하는 상품의 상표명 | 유모차 핸드머프는 `브랜드 없음`으로 확정했습니다. 쿠팡 API에는 `GENERIC`을 사용하고, 랭올 상세페이지의 `옐로픽` 표기는 유지합니다. |
| 재고 | 판매 가능 수량 | 첫 상품의 Wing 입력값은 매트 블랙 **99세트**로 고정합니다. API의 `maximumBuyCount`에는 `99`, 한 주문의 상품 단위인 `unitCount`에는 `1`을 사용합니다. |

## 공개 링크를 쿠팡 요청에 연결하기

랭올 CLI에 로그인한 곳에서 이번 상품에 사용할 전체 파일 경로를 지정합니다. 아래 예시는 대표·추가·상세 파일을 하나씩 선택하는 형태입니다.

```bash
raengol publish \
  "랭올/쿠팡/01_이번주/<상품>/썸네일/대표.png" \
  "랭올/쿠팡/01_이번주/<상품>/추가이미지/extra-01.png" \
  "랭올/쿠팡/01_이번주/<상품>/상세페이지/section-01.webp" \
  --json > published-images.json
```

Windows PowerShell에서는 출력에 `Set-Content -Encoding UTF8 published-images.json`을 사용합니다. 로그인 세션 밖에서 파일 URL을 GET했을 때 이미지의 `Content-Type`과 원본을 돌려주는지 확인합니다. `product-input.json`의 `items[]`에는 공개 대상으로 고른 **전체 랭올 경로**를 `representativeImage`, `additionalImages`, `detailImages`에 넣습니다. 상세 배열의 순서가 공개 링크 발급 순서와 달라도 입력 배열 순서대로 표시됩니다. 기존 이미지 URL도 같은 필드에 바로 넣을 수 있습니다.

쿠팡 API는 등록한 공인 IPv4에서 실행합니다. 키는 소유자 전용 파일 `~/.config/coupang-wing-upload/credentials.json`에 보관합니다. 이 파일의 업체코드와 상품 입력의 Wing 로그인 ID는 같은 판매자 계정에 해당해야 합니다. [쿠팡 키 발급 안내](https://developers.coupang.com/ko/getting-started/issue-open-api-keynew?market=KR)

```bash
python3 skills/coupang-wing-upload/scripts/wing_draft.py prepare product-input.json \
  --published-images published-images.json
python3 skills/coupang-wing-upload/scripts/wing_draft.py save-draft product-input.json \
  --published-images published-images.json
python3 skills/coupang-wing-upload/scripts/wing_draft.py get SELLER_PRODUCT_ID
```

## 첫 실행 결과

- 랭올 드라이브의 공개 링크 기능을 운영에 배포했습니다. 유모차 핸드머프에 사용한 대표 1장, 추가 8장, 상세 WebP 19개를 운영 HTTPS에서 로그인 없이 내려받아 최신 원본과 대조했습니다.
- 카테고리 `77116`에 매트 블랙 1세트, 판매가 `22,900원`, 입력 재고 99개, 출고 3일을 설정했습니다. 쿠팡 Open API로 저장한 뒤 `임시저장`과 `requested=false`, 이미지 28개를 재조회했습니다. 생성 직후 상태 반영이 늦을 때 스킬은 같은 상품 ID를 다시 조회합니다.
- 쿠팡 CDN은 움직이는 WebP 13개를 단일 프레임 PNG로 변환했습니다. HTML 상세 콘텐츠와 `IMAGE_NO_SPACE` 형식을 같은 임시저장 상품에서 검증했고 두 형식이 동일한 CDN 파일을 사용했습니다. Wing의 직접 업로드 경로에서 재생되는지는 확인이 필요합니다.
