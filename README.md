# 쿠팡 Wing 상품 등록 Codex 스킬

마진계산기와 랭올 드라이브에서 상품 자료를 모아 판매자 배송 상품을 쿠팡 Open API로 임시저장합니다. [스킬 폴더](skills/coupang-wing-upload)를 Codex의 `~/.codex/skills/`에 넣고 `$coupang-wing-upload`로 실행합니다.

## 전체 흐름

```mermaid
flowchart TD
    subgraph SETUP["최초 연결"]
        DB["랭올 운영 DB 마이그레이션"] --> APP["랭올 앱 배포와 CLI 업데이트"]
        APP --> HTTPS["운영 HTTPS에서 비로그인 파일 조회 확인"]
        KEY["쿠팡 Open API 키와 공인 IPv4 등록"] --> AUTH["쿠팡 상품 목록 조회 성공"]
    end

    subgraph PRODUCT["상품별 임시저장"]
        SHEET["마진계산기에서 상품명·판매가 확인"] --> REVIEW["카테고리·옵션·고시·배송 검토"]
        SUPPLIER["공급처 고시와 1688에서 제조사 확인"] --> REVIEW
        FILES["랭올에서 대표·추가·상세 이미지 선택"] --> PUBLISH["파일별 공개 링크 발급"]
        PUBLISH --> LINKS["비로그인 GET과 이미지 원본 확인"]
        REVIEW --> PREVIEW["등록안 미리보기"]
        LINKS --> PREVIEW
        PREVIEW --> CHECK["상품명·SKU 중복 조회"]
        CHECK --> SAVE["쿠팡 Open API로 임시저장<br/>requested=false"]
        SAVE --> ID["등록상품 ID와 임시저장 상태 재조회"]
        ID --> CDN["쿠팡 CDN에서 이미지 순서와 WebP 프레임 확인"]
        CDN --> WING["움직임이 필요한 상품은 Wing 직접 업로드와 미리보기 확인"]
    end

    HTTPS --> PUBLISH
    AUTH --> REVIEW
```

1. **상품 자료 확인.** `마진계산기`에서 선택한 상품의 노출 상품명, 판매가, 검색어를 읽습니다. 랭올 드라이브의 `랭올/쿠팡/<상태>/<상품>/`에서 대표 썸네일 1장, 추가 이미지, 번호순 상세페이지 WebP를 고릅니다. 시트는 Google Sheets API 읽기 권한을 연결하거나 지정한 작업 탭에서 조회합니다.
2. **카테고리와 등록값 검토.** 쿠팡 API에서 카테고리 코드와 필수 구매옵션, 검색 필터, 상품정보제공고시, 인증 요건을 확인합니다. `매트 블랙`처럼 실제 색감이나 마감을 드러내는 색상명을 쓰고, 공급처 자료와 1688에서 제조공장명을 확인합니다. 판매자 배송과 출고 3일을 기본으로 검토하고, 대상 판매자의 출고지·반품지·배송비를 확인합니다. [등록 항목별 기준](skills/coupang-wing-upload/references/registration.md)
3. **이미지 HTTPS 주소 생성.** 랭올의 공개 링크 기능이 배포되면, 쿠팡에 올릴 파일을 지정해 `raengol publish --json`으로 파일별 링크를 발급합니다. 링크를 가진 사람이 로그인 없이 이미지 원본을 읽을 수 있습니다. 대표·추가 이미지는 각각 200자 이내의 파일 URL을 사용하고, 상세페이지 WebP는 원본과 섹션 순서를 유지합니다. 주소가 해제되면 해당 외부 콘텐츠의 원본 주소가 닫히므로, 삭제나 해제 전에 상품 상세페이지에 연결된 주소를 확인합니다. [쿠팡 이미지·상세 콘텐츠 규격](https://developers.coupang.com/ko/api/products/product-creation?market=KR)
4. **요청 미리보기와 임시저장.** `prepare`에서 마진계산기 값, 옵션, 공개 URL의 매핑을 확인합니다. `save-draft`는 카테고리 메타정보와 기존 상품명·SKU를 검사하고, 상세 이미지를 파일별 `IMAGE_NO_SPACE`로 구성해 공식 API의 `requested=false`로 상품 한 개를 저장합니다.
5. **저장 결과 확인.** `sellerProductId`로 다시 조회해 `임시저장`을 확인하고 이미지 개수와 상세 섹션 순서를 대조합니다. 움직이는 WebP가 있으면 쿠팡 CDN에서 실제 프레임을 확인합니다. 첫 상품의 API 검증에서는 움직이는 WebP가 정지 PNG로 변환됐습니다. 움직임이 필수인 상품은 브라우저에서 원본 WebP를 재생해 확인하고 Wing 상세설명에 파일을 직접 올려 미리보기를 확인합니다. 판매 승인 요청은 별도로 지정한 경우에 진행합니다.

## 상품마다 확인할 세 가지

| 항목 | 뜻 | 첫 상품에서 확인한 내용 |
| --- | --- | --- |
| 제조사 | 실물 제품을 생산한 공장의 이름 | 도매꾹의 제조사 표기는 `위드기프트 협력사`입니다. 1688에서 `舒城县赛迷尔儿童用品厂`의 `Hbs-1259`를 유사 제품 공장 후보로 찾았습니다. 실제 발주품을 만든 공장명은 공급 경로와 대조해 확정합니다. |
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
