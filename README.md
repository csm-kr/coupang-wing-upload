# 쿠팡 Wing 상품 등록 Codex 스킬

랭올 드라이브의 상품별 WebP 상세페이지를 쿠팡 판매자 Open API 상품 등록에 연결하는 스킬입니다.

[스킬 폴더](skills/coupang-wing-upload)를 Codex의 `~/.codex/skills/`에 넣은 뒤 `$coupang-wing-upload`로 실행합니다.

## 실행 순서

1. ego lite의 작업용 프로필에서 Google Drive의 `마진계산기`와 랭올 드라이브의 `쿠팡` 폴더에 접근할 수 있는지 확인합니다. Wing 초기 설정이 필요하면 판매자가 같은 프로필에서 Wing에 로그인하고 2단계 인증을 마칩니다.
2. 랭올 드라이브에서 대상 상품의 `상세페이지 업로드` WebP를 가져옵니다. 상품 정보와 카테고리별 필수값을 확인하고, 쿠팡에서 읽을 수 있는 이미지 URL을 상세 콘텐츠에 연결합니다.
3. 등록 대상과 중복 여부를 공식 API 조회로 확인합니다. 새 연결의 첫 실행은 상품 한 개를 판매 승인 요청 없이 저장하고, 등록 상태와 상세 이미지 표시를 확인합니다. 실제 판매 승인 요청은 요청받은 범위에서 진행합니다.

## API 연결과 검증 상태

- Wing에서 발급받은 키는 로컬 환경변수 또는 비밀 저장소에 두고, 실제 API 호출이 나가는 네트워크의 공인 IP를 등록합니다. 가령 집 Wi-Fi의 공인 IP를 등록했다면 해당 네트워크에서 첫 조회를 실행합니다. [쿠팡 키 발급 안내](https://developers.coupang.com/ko/getting-started/issue-open-api-keynew)
- 실제 계정의 API 연결과 WebP의 상세페이지 표시는 출시 전 검증 항목입니다. [상품 생성 API](https://developers.coupang.com/ko/api/products/product-creation?market=KR)
- 공개 판매자 API 목록에서 광고 캠페인 생성이나 예산·입찰가 변경 API는 확인되지 않았습니다. 쿠팡 AI스마트광고는 광고센터에서 초기 설정 후 입찰가와 키워드를 최적화합니다. [판매자 API 목록](https://developers.coupang.com/ko/api?market=KR) · [AI스마트광고 안내](https://ads.coupang.com/settings/aps)
