---
name: coupang-wing-upload
description: 마진계산기와 랭올 드라이브의 상품별 자료를 대조해 쿠팡 Wing 판매자 배송 상품을 검토하고 공식 Open API로 임시저장한다. 상품명·옵션·판매가·이미지·검색어·고시와 저장 결과를 확인할 때 사용한다.
---

# 쿠팡 Wing 상품 임시저장

1. 사용자에게 받은 상품 하나를 마진계산기 행과 랭올 드라이브 `랭올/쿠팡/<상태>/<상품>/`에 대조한다. 상품명·옵션·가격이 일치하는 행을 선택하고, `썸네일`, `추가이미지`, `상세페이지`에서 사용할 자료를 확인한다. 사용자와 화면을 볼 때는 지정한 ego lite 프로필의 같은 탭을 사용하고, 작업을 마치면 그 탭을 닫는다.
2. [등록 기준과 API 사용법](references/registration.md)을 따라 카테고리 필수값을 조회하고 확인된 상품·배송 정보를 등록안으로 만든다. 옵션명·수량·가격·대표 이미지에 검토를 요청받았으면 사용자가 확정한 값을 사용한다. 누락된 정보는 출처를 확인하고, 추정값이 필요한 경우 아직 확인되지 않은 항목을 알린다.
3. 색상은 실물과 상세페이지에서 확인되는 색감이나 마감을 담아 `매트 블랙`, `딥 블랙`, `딥 블루`처럼 구체적으로 쓴다. 색상과 수량은 카테고리의 각 구매옵션에 넣는다. [제조사 확인 절차](references/registration.md#제조사-확인)로 실제 제조공장명과 수입자 표기를 검토한다.
4. 공식 판매자 API로 상품을 하나씩 임시저장한다. 조회·검토 지시에서는 `prepare`까지만 사용한다. 실제 임시저장을 요청받으면 `save-draft`를 사용한다. 상세는 번호순 `IMAGE_NO_SPACE` 이미지 콘텐츠로 보낸다. 저장 후 `sellerProductId`와 `임시저장` 상태를 재조회하고 쿠팡 CDN의 이미지 개수·순서·프레임을 확인한다. 움직이는 WebP가 정지 이미지로 바뀌면 동일한 임시저장 건에 사용할 원본을 준비하고, 원본 브라우저 미리보기에서 섹션 순서와 재생을 확인한다. Wing의 기본 등록 이미지 업로드는 사용자에게 화면을 넘겨 진행한다. 판매 승인 요청은 사용자가 별도로 지정했을 때 해당 공식 승인 API로 처리한다.

## 계정과 자료 접근

- 쿠팡 API 실행은 등록된 공인 IPv4에서 수행한다. `scripts/wing_draft.py`는 `~/.config/coupang-wing-upload/credentials.json`의 `vendor_id`, `access_key`, `secret_key`를 읽는다. 파일은 현재 사용자 소유의 권한 `0600`으로 둔다. `vendorUserId`는 대상 업체에 소속된 Wing 로그인 ID다. 활성 자격 증명은 공식 상품 목록 읽기로 확인한다. [쿠팡 키 발급 안내](https://developers.coupang.com/ko/getting-started/issue-open-api-keynew?market=KR)
- Google Sheets API 인증이 있으면 `마진계산기`의 대상 범위를 읽는다. 브라우저 작업에는 지정한 ego lite 프로필 하나를 사용하며, 계정 인증과 2단계 인증은 사용자가 한다. 랭올 드라이브 CLI가 준비된 호스트에서는 `raengol ls`와 `raengol pull`로 원본 자료를 가져온다. [Google Sheets 범위 조회](https://developers.google.com/workspace/sheets/api/reference/rest/v4/spreadsheets.values/get)
- Wing 초기 키 발급과 UI에서만 가능한 검토는 사용자에게 화면을 넘긴다. 쿠팡 측 자동 처리는 공식 판매자 Open API로 진행한다. [쿠팡 AI 이용 정책](https://www.coupang.com/np/policies/ai-policy)
