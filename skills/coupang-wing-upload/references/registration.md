# 판매자 배송 상품 등록 기준

## 자료와 입력값

| 항목 | 적용 기준 |
| --- | --- |
| 상품명 | 마진계산기 상품명이 확정된 경우 그대로 가져온다. 미확정이면 쿠팡에서 핵심어를 검색하고 자사 상세페이지의 핵심 소구점을 골라 이름을 만든다. 옐로픽 상품은 옐로픽을 제목 맨 앞에 둔다. 사용자가 확인을 요청했다면 승인 후 마진계산기 상품명, Wing 등록상품명 및 노출상품명에 확정명을 동일하게 입력한다. 필요하면 구매옵션 정보를 제외한 제품명을 별도로 확인한다. |
| 브랜드와 품번 | 판매자가 무브랜드로 처리하는 상품에는 GENERIC을 쓰고 제목에 확정된 옐로픽 표기를 유지한다. 브랜드 추가 없이 진행하라는 지시가 있으면 Wing 브랜드 신규 등록을 하지 않는다. 공식 GTIN 또는 제조사 품번이 있으면 실물 표기나 공급처 자료와 대조한다. 공식 식별번호가 없는 무브랜드 상품은 쿠팡의 예외를 적용한다. [쿠팡 식별번호 정책](https://developers.coupang.com/ko/notices/clarification-on-product-identifier-gtinmodel-number-requirement-and-scopepublis) |
| 카테고리와 옵션 | 후보 카테고리의 정확한 하위 코드와 메타정보의 필수 구매옵션·허용값·단위를 확인한다. 자사 상세페이지에서 확인한 실물 색감과 마감, 치수, 수량 단위를 사용하고 판매자가 확정한 옵션만 등록한다. 자사 치수표나 공급처의 추가 옵션은 판매 구성을 넓히는 근거로 쓰지 않는다. 터치 기모 방한장갑은 매트 블랙 L 1켤레만 등록하며 치수는 총길이 약 23.5cm, 손바닥 너비 약 8~9cm다. 유모차 핸드머프는 77116에서 매트 블랙 1세트와 분리형을 사용한다. 유모차 핸드머프의 확정 재고는 99, 판매 단위는 1이다. |
| 가격 | `salePrice`는 해당 옵션의 시트 판매가를 그대로 쓴다. 임시저장의 `originalPrice` 기본값은 판매가의 두 배이고 자동 가격 조정은 `active: false`다. 판매 승인 전에 소비자에게 표시할 할인율 기준가의 근거를 확인한다. [가격 설정](https://developers.coupang.com/ko/api/products/product-creation) · [가격 비교 표시 기준](https://www.law.go.kr/admRulLsInfoP.do?admRulSeq=2100000184414) |
| 대표·추가 이미지 | `썸네일` 중 확정한 대표 1장과 `추가이미지` 파일을 사용한다. 대표는 3MB 이하 정사각형 JPG 또는 PNG, 추가 이미지는 최대 9장이다. 이미지 URL이 로그인 없이 원본을 반환하는지 확인한다. |
| 상세페이지 | `상세페이지`의 WebP를 섹션 번호순으로 정리하고, 움직이는 파일을 식별한다. 정지 이미지는 쿠팡이 읽을 수 있는 HTTPS URL을 확보해 API에 `IMAGE_NO_SPACE`와 `detailType=IMAGE`로 보낸다. 움직임이 필요한 원본은 같은 임시저장 상품의 Wing 화면에서 파일을 업로드한다. 랭올 URL을 API로 등록한 유모차 핸드머프에서는 움직이는 WebP가 정지 PNG로 변환됐다. [상품 생성 규격](https://developers.coupang.com/ko/api/products/product-creation) · [Wing 상품등록 안내](https://marketplace.coupang.com/mba/listing) |
| 검색 필터 | 실제로 판매하는 옵션의 치수를 우리 상세페이지에서 확인한다. 분리 여부와 성별을 해당 카테고리 허용값으로 입력하고, 겉감은 실제 공급품의 자료와 대조한다. 예를 들어 카테고리 `77116`의 성별 허용값 중 하나는 `남녀공용-성인용`이다. |
| 검색어 | 시트의 핵심어와 승인된 경로에서 얻은 쿠팡 연관 검색어, 관련 경쟁 상품의 검색어를 모아 중복을 제거한다. 단어당 20자 이내, 최대 20개다. 카탈로그 상품 검색은 상품 조회에 쓸 수 있고, 연관 검색어 목록은 사용자가 보거나 제공한 자료에서 확보한다. [검색어 제한](https://developers.coupang.com/ko/faq/what-are-the-rules-for-search-keywords-for-product-listing) · [카탈로그 검색](https://developers.coupang.com/ko/api/products/coupang-find-search-api) |
| 제조사와 인증 | 1688 또는 공급처 문서에서 실제 제품의 제조사나 수입자를 확인한다. 상품별 인증은 [KC 인증 확인](#kc-인증-확인)을 따른다. |
| 상품정보제공고시 | 카테고리에 맞는 고시 양식 하나를 선택한다. 소재·치수·제조국은 상품 자료의 확인값을 적고, 소재 칸에는 소재명만 넣는다. `제조자(수입자)`의 표기는 아래 제조사 확인 절차를 따른다. 취급 시 주의사항은 실제 상세페이지를 참조하도록 하고, 품질보증기준에는 ‘제품 이상 시 공정거래위원회 고시 「소비자분쟁해결기준」에 의거하여 보상합니다.’를 사용한다. A/S에는 해당 판매자가 지정한 업무 연락처를 입력한다. |
| 배송과 판매 조건 | 판매자 배송과 출고 소요일 3일이 기본이다. 택배사·배송비·출고지·반품지·반품비·재고는 판매자 설정과 대상 상품을 확인한다. 로켓그로스는 별도 요청 때 다룬다. 기본값은 병행수입 아님, 전체 연령, 1인당 구매 제한 없음, 판매 기간 설정 안 함, 과세다. Wing 화면에서는 `설정 안 함`을 선택한다. 날짜가 필수인 Open API에서는 시작일과 장기 종료일 `2099-12-31T00:00:00`을 사용한다. [상품 수정 규격](https://developers.coupang.com/ko/api/products/modify-product) |

## 제조사 확인

1. 마진계산기의 실제 공급처 상품에서 상품번호, 상품정보제공고시, 제조사와 수입자 표기를 확인한다. 사진과 함께 치수, 소재, 체결 방식, 구성, 포장 또는 모델 표기를 기록한다.
2. 1688에서 공급처의 원본 이미지와 제품 특성으로 동일한 제품을 찾는다. 제조공장은 공급처 문서, 실물 라벨 또는 확인 가능한 동일 모델과 조달 관계로 확정한다. 확인한 상품 링크와 중국어 공장명은 검토안에 남긴다.
3. 상품 주요 정보의 `제조사`에는 확인된 중국 공장명을 영어로 적는다. 공식 영문명이 있으면 그 표기를 우선한다. 공장이 확인되지 않으면 `옐로픽 협력사`를 쓴다. 상품정보제공고시의 `제조자(수입자)`는 `<동일한 제조사 표기> (수입자: 옐로픽)` 형식으로 작성한다. 소재에는 `(공급처 표기)` 같은 출처 설명을 쓰지 않는다.
4. 공장 상세 주소는 공식 영문 표기가 있으면 그대로 쓰고, 중국어 주소만 있으면 확인된 번지·도로명·구·현·시·성·우편번호를 영문으로 표기한다. 검토안에는 중국어 원문과 출처 링크를 함께 남긴다. 배송 출발지만 확인된 경우에는 확인된 지역을 영어로 기록하고 상세 주소는 미확인으로 표시한다. 유모차 핸드머프의 1688 후보에는 배송 출발지 `Lu'an, Anhui, China`를 적용한다. [1688 상품](https://m.1688.com/offer/892851696429.html)

## KC 인증 확인

1. 등록 전에 공급처 상품명·상세 고시·첨부 서류와 확보한 실물 라벨에서 KC 표시를 확인한다. 인증서나 성적서의 모델·제조사 또는 수입자·시험 기준을 실제 판매 옵션과 대조한다. `NOT_REQUIRED`는 공식 기준으로 해당 상품이 인증·신고 대상이 아님을 확인했을 때만 사용한다. 근거가 불충분하면 확인이 필요한 문서와 옵션을 검토안에 적는다. [제품안전정보센터](https://www.safetykorea.kr/policy/targetsSafetyStandard)
2. 확인된 유형은 카테고리 메타정보에 `OPTIONAL`로 표시되더라도 해당 옵션의 `certifications`에 넣는다. `dataType=CODE`에는 인증기관의 발급 번호를 입력하고, `dataType=NONE`에는 유형만 넣는다. 예를 들어 바라클라바의 방한용 마스크 공급자적합성확인에는 `KC_HOUSEHOLD_QUALITY`를 사용한다. 시험성적서 번호는 인증기관의 발급 번호와 구분한다. [쿠팡 상품 생성 규격](https://developers.coupang.com/ko/api/products/product-creation) · [국가기술표준원 공급자적합성확인](https://www.kats.go.kr/content.do?cmsid=51)
3. 같은 상품 ID를 재조회하고 옵션별 인증 유형과 필요한 번호·구비서류가 저장됐는지 확인한다. 기존 임시저장의 다른 필드를 수정할 때도 확인된 인증 정보를 함께 보존한다.

## 움직이는 WebP 확인과 직접 업로드

1. 랭올의 `상세페이지` 원본 `.webp`를 Windows에 내려받아 번호순으로 정리한다. 원본별 크기와 프레임 수를 확인한다.
2. 신규 초안은 상품 정보·대표·추가 이미지와 예비 정지 상세 한 장을 API로 임시저장한다. 전체 상세 원본은 Windows에서 Wing 한 탭으로 올리므로 랭올 공개 링크는 API로 전달할 파일에만 발급한다.
3. 예슬 프로필의 Wing에서 같은 상품을 열고 `상세설명 → 이미지 업로드`를 연다. 옵션별 등록이면 해당 옵션의 `수정하기`에서 `이미지 추가`를 쓴다. 사용자가 승인한 ego lite 세션에서 여러 파일을 선택한다. 이미지가 준비되면 원본 번호와 대조해 빠진 파일만 다시 올린다. 전체 원본을 확보한 다음 예비 이미지를 제거하고 상품을 임시저장한다. [Wing 상품등록 안내](https://marketplace.coupang.com/mba/listing)
4. 쿠팡 Open API로 같은 상품 ID와 임시저장 상태를 확인하고, 쿠팡 CDN의 상세 순서와 각 파일의 프레임을 원본과 대조한다. 순서나 상품 필드를 변경할 때는 최신 응답의 `items[].contents[].contentDetails[].content`에 있는 `vendor_inventory/…` 상대 경로를 재사용한다. 수정 후에는 상품 상태와 대상 상세 이미지의 재생을 다시 확인한다.

## 공식 API로 검토하고 임시저장

스킬 폴더에서 아래 명령을 실행한다. API 응답에 판매자 연락처와 주소가 포함될 수 있으므로 필요한 값만 검토안에 옮긴다.

```bash
python3 scripts/wing_draft.py category-list
python3 scripts/wing_draft.py category-meta 77116
python3 scripts/wing_draft.py list '핸드머프'
python3 scripts/wing_draft.py outbound
python3 scripts/wing_draft.py returns
python3 scripts/wing_draft.py prepare /path/to/product-input.json
python3 scripts/wing_draft.py save-draft /path/to/product-input.json
python3 scripts/wing_draft.py get SELLER_PRODUCT_ID
```

- 랭올 공개 링크를 쓰는 경우, 배포된 랭올 CLI에서 선택한 파일들의 `raengol publish ... --json` 출력을 확보한다. 이미지 입력에 랭올 전체 파일 경로를 넣고, 두 명령에 `--published-images /path/to/published-images.json`을 추가한다. 쿠팡이 로그인 없이 파일을 GET할 수 있는지 확인한다.
- 입력 파일은 [상품 생성 API](https://developers.coupang.com/ko/api/products/product-creation)의 판매자 배송 요청을 기준으로 쓴다. 등록안의 `displayCategoryCode`, `displayProductName`, `vendorUserId` 및 실제 배송·반품·A/S 필드는 상품과 판매자 확인값으로 채운다. `vendorId`는 저장 시 자격 증명의 업체코드를 사용한다.
- 각 옵션에 `itemName`, `externalVendorSku`, `salePrice`, `maximumBuyCount`, `unitCount`, `attributes`, `notices`, `certifications`, `representativeImage` URL, `additionalImages` URL 목록, `detailImages` URL 목록을 넣는다. `prepare`는 이미지 목록·상세 이미지 콘텐츠와 임시저장 요청을 보여준다. `save-draft`는 같은 입력으로 필수값과 중복을 다시 확인한다.
- `save-draft`는 요청 직전과 응답을 자격 증명 폴더 옆 `draft-requests`에 기록한다. 응답이 불확실하면 상품명·SKU로 확인하고 이전 요청 기록을 함께 확인한다. 생성 응답의 `sellerProductId`로 재조회해 상태와 가격, 옵션 및 콘텐츠를 대조한다. [상품 단건 조회](https://developers.coupang.com/ko/api/products/querying-product?market=KR)
