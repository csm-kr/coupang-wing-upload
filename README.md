# 쿠팡 Wing 상품 등록 Codex 스킬

마진계산기와 랭올 드라이브에서 상품 자료를 모아 판매자 배송 상품을 쿠팡 Open API로 임시저장합니다. 움직이는 상세 이미지는 예슬 프로필의 Wing 탭에서 올리고 저장 후 재생을 확인합니다.

## 옆 노트북에서 시작하기

1. ego lite에서 예슬 프로필을 엽니다. 한 탭에서 [쿠팡 Wing](https://wing.coupang.com/)에 판매자 계정으로 로그인하고, 2단계 인증이 뜨면 직접 완료합니다. Google Sheets API 인증이 준비되지 않았다면 마진계산기에 접근할 수 있는 Google 계정도 예슬 프로필에서 로그인합니다. 작업 중에는 같은 탭을 사용합니다.
2. 아래 명령으로 저장소를 내려받고 [스킬 폴더](skills/coupang-wing-upload)를 Codex가 읽는 위치에 연결합니다. 스킬이 이미 연결돼 있으면 연결된 저장소에서 `git pull`을 실행합니다.

   ```bash
   git clone https://github.com/csm-kr/coupang-wing-upload.git
   cd coupang-wing-upload
   mkdir -p ~/.codex/skills
   ln -s "$PWD/skills/coupang-wing-upload" ~/.codex/skills/coupang-wing-upload
   ```

3. Python 3.10 이상, `curl`, 랭올 CLI를 준비합니다. 랭올 CLI로 해당 상품 폴더를 열 수 있는지 확인합니다. Ubuntu에서 Windows의 ego lite를 사용하는 환경이라면 예슬 프로필과 연결된 Windows 호스트에서 파일 선택을 진행합니다.
4. Open API는 호출하는 컴퓨터의 공인 IPv4가 Wing에 등록되어야 합니다. `curl -4 https://api.ipify.org`로 그 컴퓨터의 IP를 확인합니다. 같은 계정의 API 키는 `~/.config/coupang-wing-upload/credentials.json`에 `vendor_id`, `access_key`, `secret_key` 필드로 보관하고 권한을 `0600`으로 설정합니다. 처음 발급할 때는 로그인된 Wing에서 진행합니다. [쿠팡 Open API 키 발급](https://developers.coupang.com/ko/getting-started/issue-open-api-keynew?market=KR)

새 Codex 대화에서 상품명만 바꿔 입력합니다.

```text
$coupang-wing-upload 바라클라바를 임시저장까지 진행해 줘. 마진계산기와 랭올 드라이브를 대조하고, 움직이는 WebP는 ego lite의 예슬 프로필에서 Wing 한 탭으로 올려줘. 저장 후 상품 ID, 상세 순서, 움직이는 이미지 개수를 확인해 줘.
```

기존 임시저장을 수정할 때는 상품 ID와 바꿀 필드를 지정합니다.

```text
$coupang-wing-upload 등록상품 ID <ID>의 판매가와 상품정보제공고시를 확인해 줘. 변경이 필요한 가격만 반영하고, 저장 후 기존 상세 WebP가 움직이는지 확인해 줘.
```

## 전체 흐름

![랭올 원본 준비, 쿠팡 API 임시저장, ego lite WebP 업로드, CDN 검증 흐름](docs/diagrams/wing-draft.svg)

[Archify 다이어그램 원본](docs/diagrams/wing-draft.workflow.json)

### 단계별 도구와 확인값

| 단계 | 처리 방법 | 확인할 내용 |
| --- | --- | --- |
| 처음 연결 | Wing에서 사용자가 로그인하고 Open API 키와 공인 IPv4를 등록합니다. | 쿠팡 Open API로 상품 목록을 조회해 판매자 계정과 접속을 확인합니다. |
| 상품 자료 조회 | Google Sheets API 읽기 권한이 있으면 사용합니다. 그 외에는 지정한 브라우저 탭에서 마진계산기를 확인합니다. | 선택한 상품 행의 노출 상품명, 판매가, 검색어, 실제 공급처 링크를 확인합니다. |
| 제조사·등록값 확인 | 공급처 고시와 1688은 자료를 직접 대조합니다. 카테고리·구매옵션·고시·인증·출고지·반품지는 쿠팡 Open API로 조회합니다. | 제조사는 확인된 중국 공장 영문명 또는 `옐로픽 협력사`를 사용하고, 고시의 수입자는 `옐로픽`으로 적습니다. 상품별로 KC를 확인해 근거가 있는 인증을 반드시 입력합니다. 임시저장은 시트 판매가, 판매가의 두 배인 정상가, 판매 기간 설정 안 함이 기본입니다. [등록 항목별 기준](skills/coupang-wing-upload/references/registration.md) |
| 랭올 원본 준비 | `raengol pull`로 WebP를 내려받고 `raengol publish --json`으로 API에 보낼 파일의 링크를 발급합니다. | 대표 1장과 추가 이미지, 번호순 상세 WebP를 정리합니다. 공개 HTTPS GET으로 대표·추가 이미지 및 예비 정지 상세 원본을 대조합니다. |
| 등록안·원본 미리보기 | 로컬에서 `prepare`를 실행하고, 브라우저에서 원본 WebP를 재생합니다. | 시트와 등록안의 값, 이미지 경로·번호, 움직이는 섹션을 확인합니다. |
| API 임시저장 | `save-draft`는 쿠팡 Open API로 상품명·SKU 중복과 카테고리 필수값을 확인하고 `requested=false`로 저장합니다. | 움직이는 상세가 필요하면 예비 정지 상세 한 장을 `IMAGE_NO_SPACE`로 넣습니다. 같은 `sellerProductId`로 초안을 다시 조회합니다. [쿠팡 상품 생성 규격](https://developers.coupang.com/ko/api/products/product-creation?market=KR) |
| 움직이는 상세 이미지 업로드 | 예슬 프로필의 Wing 한 탭에서 `상세설명 → 이미지 업로드`를 엽니다. 사용자 승인 시 ego lite로 원본 WebP를 여러 장 선택합니다. | 반영된 번호와 빠진 파일을 확인해 누락분을 추가합니다. 원본이 모두 들어가면 예비 이미지를 제거하고 Wing에서 상품을 임시저장합니다. [Wing 상품등록 안내](https://marketplace.coupang.com/mba/listing) |
| 저장 검증과 이후 수정 | 쿠팡 Open API로 같은 ID의 이미지 주소를 조회하고 쿠팡 CDN의 공개 HTTPS GET으로 파일을 확인합니다. | 원본 1번부터 마지막까지 번호와 움직임을 대조합니다. 필드나 순서를 수정할 때는 최신 저장본의 쿠팡 CDN 상대 경로를 재사용합니다. |

판매 승인 요청은 사용자가 별도로 지정한 뒤 진행합니다.

### 예슬 탭을 사용할 때 남는 위험

- **브라우저 세션과 정책.** 로그인 만료나 화면 변경으로 업로드가 중단될 수 있습니다. 인증은 사용자가 완료합니다. 상세 이미지 파일 선택과 임시저장은 예슬 프로필의 Wing 한 탭에서 하고, 상품 데이터 연동은 공식 Open API를 사용합니다. [쿠팡 AI 이용 정책](https://www.coupang.com/np/policies/ai-policy)
- **원본과 Wing 결과의 차이.** 로컬에서 재생되는 WebP도 쿠팡에서 변환될 수 있습니다. Wing 미리보기에서 움직임을 확인할 때까지 완료 상태를 `임시저장 · 재생 확인 대기`로 기록합니다. 파일을 올린 뒤에는 예전 상세 이미지 URL을 담은 API 요청이 새 상세설명을 덮어쓸 수 있으므로, 이후 수정은 최근 저장본을 조회한 뒤 필요한 필드를 바꿉니다.
- **공개 링크의 범위.** 랭올 링크를 공유받은 사람은 공개 대상 파일을 로그인 없이 열 수 있습니다. 선택한 상품 이미지 파일만 발급하고, 해제 전에 저장본이 그 링크를 참조하는지 확인합니다.

## 상품마다 확인할 세 가지

| 항목 | 뜻 | 첫 상품에서 확인한 내용 |
| --- | --- | --- |
| 제조사와 주소 | 실물 제품을 생산한 공장명과 영문 상세 주소 | 유모차 핸드머프의 공장이 확인되지 않아 제조사는 `옐로픽 협력사`, 고시는 `옐로픽 협력사 (수입자: 옐로픽)`로 임시저장했습니다. 1688에서 찾은 유사 상품의 배송 출발지는 `Lu'an, Anhui, China`입니다. [1688 상품](https://m.1688.com/offer/892851696429.html) |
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
- 카테고리 `77116`에 매트 블랙 1세트, 판매가 `22,900원`, 정상가 `45,800원`, 재고 99개, 출고 3일을 설정했습니다. 같은 상품을 재조회해 `임시저장`과 `requested=false`를 확인했습니다.
- 랭올 URL을 API에 보냈을 때 쿠팡 CDN에서 움직이는 WebP 13개가 정지 PNG로 변환됐습니다. Wing 파일 업로드로 저장된 WebP 19개의 쿠팡 CDN 상대 경로를 공식 API 수정에 다시 사용하니, 상세 순서와 움직이는 WebP 13개가 유지됐습니다. 예슬 프로필의 `상세설명 → 옵션별 등록 → 수정하기`에서 첫 이미지의 재생도 확인했습니다.

## 바라클라바 일괄 업로드 검증

- `옐로픽 바라클라바`의 시트 판매가 18,900원과 정상가 37,800원을 API로 임시저장했습니다. 움직이는 상세 원본은 예슬의 Wing 탭에서 선택했습니다.
- 첫 선택에서 19장 중 15장이 반영되어 빠진 2·7·16·17번을 추가했습니다. 예비 이미지를 제거하고 임시저장한 뒤, 공식 수정 API에 쿠팡 CDN 상대 경로를 보내 원본 순서로 맞췄습니다.
- 같은 상품의 저장본에서 WebP 19장과 움직이는 섹션 13개를 확인했습니다. Wing에서 추가분 2번의 실제 재생도 확인했습니다. 13번 섹션은 Wing 업로드 후 35프레임에서 34프레임으로 줄었으며 여러 프레임이 유지됐습니다.
