---
name: coupang-wing-upload
description: 마진계산기와 랭올 드라이브의 상품별 자료를 대조해 판매자 배송 상품을 쿠팡 Open API로 임시저장한다. 상품명·옵션·가격·이미지·고시를 검토하고 움직이는 WebP는 Wing 직접 업로드와 재생 확인까지 안내한다.
---

# 쿠팡 Wing 상품 임시저장

1. 사용자에게 받은 상품 하나를 마진계산기 행과 랭올 드라이브 `랭올/쿠팡/<상태>/<상품>/`에 대조한다. 상품명·옵션·가격이 일치하는 행을 선택하고, `썸네일`, `추가이미지`, `상세페이지`에서 사용할 자료를 확인한다. 사용자와 화면을 볼 때는 지정한 ego lite 프로필의 같은 탭을 사용하고, 작업을 마치면 그 탭을 닫는다.
2. [등록 기준과 API 사용법](references/registration.md)을 따라 카테고리 필수값을 조회하고 확인된 상품·배송 정보를 등록안으로 만든다. 상품마다 [KC 인증 확인](references/registration.md#kc-인증-확인)을 수행한다. 같은 모델에서 확인된 인증은 Wing의 선택 항목이어도 각 해당 옵션에 반드시 입력한다. 판매가는 시트 그대로, 임시저장 정상가는 판매가의 두 배, 판매 기간은 설정 안 함이 기본이다. 옵션명·수량·가격·대표 이미지에 사용자가 별도로 확정한 값이 있으면 그 값을 사용한다.
3. 색상은 실물과 상세페이지에서 확인되는 색감이나 마감을 담아 `매트 블랙`, `딥 블랙`, `딥 블루`처럼 구체적으로 쓴다. 색상과 수량은 카테고리의 각 구매옵션에 넣는다. [제조사 확인 절차](references/registration.md#제조사-확인)대로 확인한 공장명을 영어로 쓰고, 확인이 어려우면 옐로픽 협력사를 사용한다. 고시에는 수입자 옐로픽을 함께 적는다.
4. 조회·검토 지시에서는 로컬 `prepare`까지만 실행한다. 신규 임시저장은 `save-draft`로 공식 쿠팡 Open API에 `requested=false`를 보낸다. 기존 임시저장은 최신 상품을 조회해 필요한 필드만 바꾸고, 번호순 `IMAGE_NO_SPACE`의 쿠팡 CDN 상대 경로를 유지한다. 같은 `sellerProductId`를 다시 조회해 옵션별 인증 유형·번호와 이미지 순서·프레임을 확인한다.
5. 움직이는 상세 이미지가 필요한 상품은 [움직이는 WebP 확인과 직접 업로드](references/registration.md#움직이는-webp-확인과-직접-업로드)를 따른다. API 초안의 상세에는 예비 정지 이미지 한 장을 넣고, 같은 상품의 예슬 프로필 Wing 탭에서 상세 원본을 일괄 선택한다. 사용자가 승인한 경우 ego lite로 파일 선택과 임시저장을 진행한다. 원본 번호를 대조해 누락분을 올리고, 저장 후 쿠팡 CDN의 순서·프레임과 Wing 재생을 확인한다. 공식 판매 승인 API는 사용자가 별도로 승인 요청을 지시했을 때 사용한다.

## 계정과 자료 접근

- 쿠팡 API 실행은 등록된 공인 IPv4에서 수행한다. `scripts/wing_draft.py`는 `~/.config/coupang-wing-upload/credentials.json`의 `vendor_id`, `access_key`, `secret_key`를 읽는다. 파일은 현재 사용자 소유의 권한 `0600`으로 둔다. `vendorUserId`는 대상 업체에 소속된 Wing 로그인 ID다. 활성 자격 증명은 공식 상품 목록 읽기로 확인한다. [쿠팡 키 발급 안내](https://developers.coupang.com/ko/getting-started/issue-open-api-keynew?market=KR)
- Google Sheets API 인증이 있으면 `마진계산기`의 대상 범위를 읽는다. 브라우저 작업에는 지정한 ego lite 프로필 하나를 사용하며, 계정 인증과 2단계 인증은 사용자가 한다. 랭올 드라이브 CLI가 준비된 호스트에서는 `raengol ls`와 `raengol pull`로 원본 자료를 가져온다. [Google Sheets 범위 조회](https://developers.google.com/workspace/sheets/api/reference/rest/v4/spreadsheets.values/get)
- 랭올 파일 조회와 공개 링크 발급에는 랭올 CLI를 사용한다. 로컬 원본 미리보기와 공개 이미지의 HTTPS GET은 쿠팡 Open API 호출과 별개다.
- 계정 인증과 키 발급은 사용자에게 화면을 넘긴다. 상품 데이터 연동은 공식 판매자 Open API로 진행하고, 상세 파일 업로드는 Wing의 화면을 이용한다. 파일을 올린 뒤 상품 정보를 수정할 때는 최근 저장본을 조회한다. [쿠팡 AI 이용 정책](https://www.coupang.com/np/policies/ai-policy)
