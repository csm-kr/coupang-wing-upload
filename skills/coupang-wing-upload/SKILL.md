---
name: coupang-wing-upload
description: 랭올 드라이브의 쿠팡 상품별 상세페이지 업로드 자료를 가져와 쿠팡 Wing 상품을 공식 판매자 Open API로 등록한다. 필수값 검증, 상품 저장, 판매 승인 요청 및 등록 결과 확인에 사용한다.
---

# 쿠팡 상품 등록

## ego lite 로그인 준비

1. ego lite에서 사용자가 지정한 작업용 프로필을 선택하고 Google Drive를 연다. 세션이 만료됐으면 Google 로그인부터 진행하고, 계정 인증을 요청받으면 사용자에게 화면을 넘긴다. 로그인 후 `마진계산기` 접근을 확인한다.
2. 같은 프로필에서 랭올 드라이브를 열고 Google 계정으로 로그인한다. `쿠팡` 폴더를 열 수 있는지 확인한다. 계정 인증이나 2단계 인증이 뜨면 사용자에게 화면을 넘긴다.
3. Wing 초기 설정이 필요하면 같은 프로필에서 사용자가 [쿠팡 Wing](https://wing.coupang.com/)에 직접 로그인하고 2단계 인증을 완료하도록 안내한다. 키 발급과 판매자 계정 설정은 사용자가 Wing에서 진행한다. 기존 API 연결이 유효하면 상품 등록 단계는 Open API로 진행한다.

## 셀러 연결

- Wing 판매자 계정의 API 발급 상태는 사용자가 직접 연 뒤 키를 가리고 제공한 화면으로 확인한다. 기존 키의 동작 여부는 대상 판매자 계정에 대한 공식 읽기 요청으로 확인할 수 있다. 키 발급 메뉴는 Wing 우측 상단 아이디 아래 `판매자정보` 또는 `추가판매정보`에 있다. 자체개발로 연동하면 API를 실행할 PC나 서버의 공인 IP를 등록한다. 인증 실패 시 계정 상태, 키 유효기간, IP, 최초 발급 후 권한 반영 여부를 확인한다. [공식 발급 안내](https://developers.coupang.com/ko/getting-started/issue-open-api-keynew)
- API 요청에는 대상 계정의 업체코드(`vendorId`) 및 채널별로 필요한 Wing 판매자 로그인 ID(`vendorUserId`)를 구분해 쓴다. 서명용 Access Key와 Secret Key는 런타임의 비밀 저장소 또는 환경변수로만 전달한다. Wing 브라우저 세션은 API 자격 증명과 별개다. 상품 등록과 상태 조회에는 공식 판매자 Open API의 서명 규격을 사용한다. [공식 판매자 Open API](https://developers.coupang.com/ko/getting-started/coupang-open-api?market=KR)
- Wing과 광고센터는 쿠팡에서 공식적으로 허용한 인터페이스를 통해서만 다룬다. 광고 집행 자동화는 해당 계정에 허용된 공식 광고 연동 방식이 확인된 경우에 검토한다. [쿠팡 AI 이용 정책](https://www.coupang.com/np/policies/ai-policy)

## 상품과 등록 요청 확인

1. 같은 ego lite 프로필로 랭올 드라이브의 `쿠팡` 폴더에서 대상 상품의 `상세페이지 업로드` 자료를 찾아 WebP 파일을 가져온다. 자료에 여러 이미지가 있으면 파일명, 순서, 상품과의 일치 여부를 확인한다.
2. 대상 판매자 계정, 등록할 상품과 옵션, 판매 방식을 확인한다. 해당 채널의 상품 생성 문서에서 요청 본문, 허용값과 응답을 확인한다. [마켓플레이스 상품 생성](https://developers.coupang.com/ko/api/products/product-creation?market=KR) · [로켓그로스 및 동시 운영 상품 생성](https://developers.coupang.com/ko/api/rocket-growth/product-creation-rocket-growth-rocket-growthmarketplace-hybrid-products?market=KR)
3. 상세 이미지는 `items[].contents`에 넣는다. 마켓플레이스 공식 예제는 `contentsType=HTML`과 `contentDetails`의 `detailType=TEXT`에서 `<img src="…">`로 이미지 URL을 참조한다. 쿠팡이 로그인이나 쿠키 없이 읽을 수 있는 지속 URL을 사용한다. WebP 호환성은 실제 화면 표시까지 확인한다. 호환 문제가 확인된 정지 WebP는 원본을 보존하고 JPG 또는 PNG 파생본을 만들 수 있다. 애니메이션 WebP는 움직임을 유지할 수 있는 형식을 먼저 검증하고 유지할 수 없으면 해당 파일의 처리 방식을 사용자와 정한다. [상품 상세 콘텐츠 규격](https://developers.coupang.com/ko/api/products/product-creation?market=KR)
4. 확인한 자료에 맞춰 제목, 상품별·옵션별 식별자, 카테고리, 가격, 재고, 대표 이미지, 상세 콘텐츠, 출고·반품 정보, 상품 고시 및 인증 데이터를 매핑한다. 마진계산기의 가격이나 마진 자료는 대상 상품 행 및 옵션을 확인한 후 필요한 값의 보조 근거로 사용한다. 카테고리 메타데이터에서 품목별 필수 옵션, 고시 및 인증 요구를 확인한다. Wing의 신규 API 키 발급 안내가 적용되는 계정은 브랜드, 상품 식별정보(GTIN 또는 품번), 필수 구매옵션이 모두 확인된 상품만 등록한다. 누락 시 필요한 값을 알려주고 등록을 보류한다. [판매자 API 목록](https://developers.coupang.com/ko/api?market=KR)
5. 읽기 전용 조회로 대상 계정과 기존 상품을 확인할 수 있으면 등록 전에 확인한다. 기존 상품과 일치하는 SKU 또는 등록 ID가 있으면 기존 상태를 알려주고 같은 상품을 새로 생성하지 않는다. 작성·검토 요청이면 실제 호출에 사용할 본문과 필요한 보완 항목을 전달한다.

## 저장 및 확인

1. 실제 등록을 요청받으면 지정된 상품에 공식 상품 생성 API를 호출한다. 새 연동의 첫 실행은 중복 확인을 마친 상품 한 개를 `requested=false`로 저장한다. 공식 상품 재조회와 상세 이미지 표시를 확인한 뒤 요청 범위의 다음 작업을 진행한다. 이후 등록도 `requested=false`가 기본이다. 사용자가 판매 승인 요청까지 지정한 경우, 첫 실행 검증 이후 채널 문서에 따라 승인 요청을 실행한다. 같은 범위에 대해 이미 받은 실행 지시는 다시 확인받지 않는다.
2. 생성 응답에서 `sellerProductId`와 결과를 기록하고 공식 상품 조회 API로 등록 결과를 확인한다. 판매 승인 요청을 실행했다면 조회 결과의 요청 상태를 확인한다. 계정, 상품·옵션, 판매 방식, 등록 ID와 상태를 사용자에게 전달한다.
3. 요청을 보낸 후 타임아웃이나 응답 누락이 생기면 상품 조회 또는 목록에서 SKU, 기존 등록 정보와 대조한다. 일치 여부를 확인하기 어려우면 미확정으로 남긴다. 생성 여부가 미확정인 요청은 반복하지 않는다.
