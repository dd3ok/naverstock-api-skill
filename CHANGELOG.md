# 변경 이력

사용자에게 영향을 주는 변경과 검증 범위를 기록합니다. 날짜는 한국시간(KST) 기준입니다. `Unreleased`는 다음 릴리스에 포함할 미출시 변경이며, 버전 태그를 발행했다는 뜻은 아닙니다. 과거 릴리스의 검증 환경과 결과는 당시 기록으로 보존합니다.

## Unreleased

2026-12-01 국내 종목명·코드만 필요할 때 공개 상세 요청 한 건으로 확인하는 방법과 브라우저별 약관 화면 관찰을 [스크립트 예시](references/script-cookbook.md#국내-주식)에 기록했습니다. 국내 종목 상세 명령의 도움말에 영숫자 코드 예시를 추가했습니다.

## v1.1.0 — 2026-11-19

`v1.0.0` 이후 누적된 공개 API 점검·확장(WiseReport v3 및 레거시 조건검색 통합, KRX 애프터마켓 장 상태·`indicators-v1`, 국내 v3/저PBR/`tradingTrend`/ETF·해외 섹터/선물/뉴스·펀드·시장지표·가상자산·증시캘린더·토픽 확장, `category_detail.py` v2/Zod 계약 복구), 안전성·입력 검증 강화(`research_check.py`, 리다이렉트·조기 EOF·무시 필터·개인정보 차단) 및 Python 3.14 런타임 기준 전환(Python 3.10–3.13 지원 종료)을 포함한 첫 부 버전 릴리스입니다. 상세 릴리스 노트는 [v1.1.0 릴리스](https://github.com/dd3ok/naverstock-api-skill/releases/tag/v1.1.0)를 참고하세요.

### 2026-11-18 — 브라우저·정적 청크 재점검 및 변경·신규 API 반영

- **실제 브라우저·네트워크·정적 청크 점검:** `ego-browser`로 `stock.naver.com` 홈·국내·해외·시장지표·가상자산·뉴스·리서치·공지·종목토론·공모주·펀드의 탭·정렬 버튼·페이징·하위 링크와 92개 Next.js `_next/static/chunks/*.js`를 점검하고, 저빈도(`>=1.25s` 간격) 무인증 API 71건 및 `research_check.py --category COMPANY --live`로 실응답을 재확인했습니다.
- **카테고리 상세·랭킹 live 계약 수정 (`scripts/category_detail.py`):** 기존 `/api/domestic/market/{upjong|theme|group}/list`가 404 HTML을 반환함에 따라 `fetch_ranking`/`resolve_category_no`가 `/api/stockSecurity/rankings/v2/domestic/{industries|themes|groups}`와 `no`/`code` 키를 모두 처리하도록 갱신했습니다. `fetch_stocklist`는 현재 Zod 검증에 맞춰 `sortType`/`sortDirection`/`size`를 사용하고 `marketType=ALL` 전송을 생략하며 `{content}`/`{items}`/`list`를 모두 수용합니다. `naverstock_api.py`의 재무 정렬 실패 안내는 기존 HTTP 500과 함께 현재 HTTP 400 응답에도 적용됩니다.
- **신규 공개 엔드포인트·옵션 추가(기존 CLI 계약 호환):**
  - `naverstock_api.py`: `/api/marketcalendars/`(GET)와 `/api/marketcalendars/v1/{weekly-summary,overview,events/search}`(읽기 전용 POST), `/api/news/home`, `/api/autocomplete/opentalk/channelinfo`, `/api/fund/funds/prices`를 allowlist에 추가했습니다.
  - `home.py`: `trading-sessions`, `calendar-today`, `news-home`, `indicators --additional-info`, `money-story --sort`를 추가했습니다.
  - `market_stock.py`: `low-pbr`(`/market/stock/kr/management/lowPbr`)을 추가했습니다.
  - `stock_detail_pages.py`: `daily-prices-paged`, `order-book-v2`, `broker-trades-v2`, `investor-trend-v2`, `investor-trend-paged`, `earning-calls`, `etf-detail flow-sum`을 추가했습니다.
  - `foreign_stock.py`: `sector-items-v2`, `stock-world-news-v1`, `futures-basic`, `futures-prices`, `chart-meta --asset-type futures`를 추가했습니다.
  - `marketindex.py`: `exchange-rates-v2`, `bond-nations`, `indicator-chart`를 추가했습니다.
  - `crypto.py`: `rank-search`, `overview-briefing`, `foreign-interval-chart --exchange CBOE`를 추가했습니다.
  - `news.py`, `research.py`, `discussion.py`, `fund.py`: 각각 `world-news-v1`/`home-feed`, `industries`, `topics`/`recommended-topic-posts`/`rankings-with-stats`, 일괄 `prices`를 추가했습니다.
- **문서·제한·폴링 메모 갱신:** 프론트엔드 실시간 폴링이 `https://polling.finance.naver.com/api/realtime/...`로 이동한 현황(`stock.naver.com/api/polling/*` 200 유지 포함), `/api/securityService/marketindex/standardInterest` 단일 경로 200 복귀, `/api/foreign/market/home/notableETF` 404 vs `/api/stockSecurity/etfs/v2/foreign` `return1Month` 200, `/api/community/discussion/posts?itemCode=005930` 200 동작을 문서에 반영했습니다.

**검증:** `python -m compileall -q scripts`, 전체 단위 테스트, `ruff check`, 모든 스크립트 `--help`, 임시 설치 스모크 테스트를 실행해 검증했습니다.

### 2026-09-22 — 작업 경계 명확화

- 제외 대상인 사용자 프로필과 지원되는 공개 코인 프로필을 구분하고, 코인 프로필을 `crypto.py` 라우팅에 명시했습니다. 중복된 결과 보고 지침도 정리했습니다.

### 2026-09-21 — 스킬 안내와 조회 계약 보완

- 투자자 동향 집계의 시작일·종료일을 함께 받도록 하고, 한쪽 날짜나 빈 날짜가 조용히 무시되던 동작을 수정했습니다.
- 뉴스 홈 집계의 7개 개수 옵션에 로컬 범위 0–500을 적용하고, 범주 순위를 1–500으로 제한해 잘못된 값은 요청 전에 거절합니다. 뉴스 0 입력과 명시적 범주 번호의 동작은 유지합니다.
- 공통 조회 절차와 분야별 확인 사항을 분리하고, 스킬 설명의 선택 단서·ETF/ETN 라우팅·리서치 홈의 중단 기준을 보완했습니다.

- 스킬 설명을 공개 데이터 조회·API 점검으로 줄이고, 안전 경계와 분야별 라우팅은 본문에 유지했습니다.
- Hermes Agent·OpenClaw 설치 경로와 제품별 명시 호출법을 추가했습니다. Codex 전용 메타데이터와 공통 스킬 안내를 구분했습니다.
- 스킬 루트 기준 절대 경로 실행과 현재 작업 폴더 기준 출력 경로를 명시하고, 별도 작업 폴더에서의 설치 검증·평가 기준을 보완했습니다.
- 설명의 특정 문구를 고정하던 테스트를 형식 검사로 정리했습니다. 설치 안내 정리 단계에서는 API 동작·CLI 옵션·런타임 의존성을 변경하지 않았습니다.

**설치 안내 정리 당시 검증:** Python 3.14.7에서 306개 테스트, Ruff, 스킬 형식 검사와 전체 스크립트 도움말을 통과했습니다. 공백·한글이 있는 별도 설치 경로에서 도움말과 요청 계획을 실행하고, 결과가 사용자 작업 폴더에 저장되는 것을 확인했습니다. 제품별 자동 선택·실행 호환성은 별도 검증 대상입니다.

### 2026-09-16 — 공개 페이지 점검과 API 조회 확장

- 국내외 목록·상세, 공모주, 시장지표, 가상자산, 뉴스·리서치·공지·토론, 검색·펀드를 직접 브라우징했습니다. UI·요청 URL·실응답 증거와 미검증 분기를 구분해 API 문서를 보완했습니다.
- 국내 주식 v3, 미국 ETF v2 목록·분류, 국내 ETF v3 선택, 인기 ETF 원시 순위·집계, 가격 스냅샷·커서 일별 시세, 리서치 인접 상세 명령을 추가했습니다. 기존 버전·명령 기본값과 원형 JSON은 유지합니다.
- 공모주 상세·정보·전체뉴스·토론을 추가했습니다. IPO의 A접두사·빈 뉴스 query·음수 offset을 보존하고 토론의 기존 개인정보 제거를 유지합니다.
- `home.py market-status`로 국내외 7개 거래소의 현재 장 상태와 세션 시간표를 조회합니다. 소문자 `--exchange`를 최대 7번 반복하며, 생략하면 7개 전체를 한 번 요청합니다.
- `home.py exchange-sessions`로 거래소별 상품 세션을 조회합니다. 기본 krx/nxt, 최대 9개 거래소를 지원하며 현재 장 상태와 별도의 응답 구조를 유지합니다.
- `home.py indicators-v1`로 국내·해외 지수와 환율·채권·원자재를 조회하고 시장 등락 분포·투자자/프로그램 수급을 선택합니다. 다섯 코드 그룹 합계 최대 30개이며 부가 옵션의 생략·true·false를 구분합니다. 정상 빈 그룹과 원본 응답 구조를 유지합니다.
- 기존 `market-info`, `operating-time`, `indicators`의 경로·기본값·출력은 유지합니다. 자동 폴링·재시도·fallback과 런타임 의존성을 추가하지 않았습니다.
- 9월 14일 KRX 애프터마켓에 따른 장 상태·기준가·통합 시세 설명을 보완했습니다. profile 경로와 NXT 원시 차트는 계속 미지원입니다.

**검증:** 현재 공개 코드와 무인증 응답에서 거래소 7개, KOSPI·.IXIC와 두 부가 옵션을 함께 true/false로 설정한 표본을 확인했습니다. 후속 점검에서는 공개 GET 24회의 유효 JSON과 주요 6종의 다음 페이지, USD·채권 2종·원자재 2종을 확인했습니다. Python 3.14.7에서 306개 테스트와 Ruff 검사를 통과했습니다.

**관찰 범위:** 신규 API의 최초 배포일, 휴일·실제 장 전환, 전체 이력 종료, 모든 상품·기간·필터 조합과 수치 정확성은 확정하지 않았습니다. [새 명령의 계약](references/api-home-market-fund.md#거래소-통합-장-상태)

### 2026-09-07 — 문서·API 정비, main 반영 및 새 버전 미출시

#### README와 릴리스 안내 정비

- README에 최신 릴리스 배지, 문서 바로가기와 안내표, 저장소 구성, 유지보수 명령을 추가했습니다.
- `main` 설치와 태그 고정 설치를 구분하고, CLI 호환성과 Python 지원 종료에 대한 버전 정책을 명시했습니다. 새 버전은 발행하지 않았습니다.
- 기존 체크리스트에 변경 이력·호환성 전환·릴리스 본문 확인 항목을 보완했습니다. API 동작과 런타임 의존성은 변경하지 않았습니다.
- GitHub `v1.0.0` 릴리스의 깨진 한글과 `v0.1.0`의 줄바꿈 표시를 수정했습니다. 버전·발행일·대상 커밋과 당시 검증 기록은 유지했습니다.

#### 리서치 소량 검증과 요청 처리 개선 — PR #14

[PR #14](https://github.com/dd3ok/naverstock-api-skill/pull/14) · 머지 커밋 `bf94b07`

- **Python 지원 변경:** Python 3.14의 최신 패치 버전만 지원·검증합니다. Python 3.10~3.13 CI 매트릭스와 호환성 유지 정책을 종료했습니다.
- **리서치 검증 도구 추가:** `research_check.py`는 기본 실행에서 요청 계획만 출력합니다. `--live`를 지정하면 한 카테고리의 첫·다음 페이지를 최대 2회 조회하고, 첫 응답 처리 후 1초 이상 기다립니다. 응답 구조·정상 빈 목록·ID 중복·실패·미실행을 구분합니다.
- **접근 제한 후 중단:** `research.py home`은 403·429·3xx·비정상 JSON에서 후속 조회를 멈춥니다. 완료한 결과와 실패 섹션을 보존하고 이후 섹션은 `not_run`으로 표시합니다. 일반 404·500의 부분 실패 처리는 유지합니다.
- **요청 전 입력 검증:** 선택한 업종 페이지·페이지 크기와 리서치 홈의 활성 섹션 조건을 첫 요청 전에 검증합니다. 사용하지 않는 업종·홈 섹션 옵션은 검증하지 않습니다.
- **잘못된 페이지·날짜 거부:** 리서치 v2 목록의 0·음수 페이지를 첫 페이지로 보정하던 동작을 제거했습니다. `YYYY-MM-DD`·`YYYYMMDD`의 실제 달력 날짜와 시작일·종료일 순서를 검증합니다. 유효 입력의 페이지 상한과 v1의 0-based `index`는 유지합니다.
- **오류 종류 구분:** 검증 요약의 `errorKind`로 타임아웃·잘못된 JSON·응답 크기 초과 등을 구분합니다. 원격 오류 원문을 요약에 포함하지 않으며 기존 `NaverStockAPIError.as_dict()` 형식은 유지합니다.
- **유지보수 검사:** 문서의 로컬 링크·섹션 앵커 검사와 설치본의 기본 계획 실행 검사를 추가하고 Ruff 버전을 고정했습니다.

진행 상태 파일, 자동 재시도·재개, 새 런타임 의존성은 추가하지 않았습니다. 결과 파일은 `--output`을 명시한 경우에만 저장합니다. [사용법과 결과 해석](references/script-cookbook.md#리서치-소량-검증)을 참고하세요.

**검증:** [머지 후 CI](https://github.com/dd3ok/naverstock-api-skill/actions/runs/34101410655)에서 Python 3.14.7의 282개 테스트와 전체 단계가 통과했습니다. COMPANY v2의 `index=0/1&size=2` 실응답은 각각 2건이며 ID 비중복을 확인했습니다. 이 표본으로 모든 카테고리·필터·끝 페이지나 금융 수치 정확성을 검증한 것은 아닙니다.

#### 네이버 API 관찰 기록과 안전장치 갱신 — PR #13

[PR #13](https://github.com/dd3ok/naverstock-api-skill/pull/13) · 머지 커밋 `ed15397`

- 현재 네이버증권 화면·하위 탭·연결 페이지·정적 코드와 실응답을 대조해 API 경로, 파라미터, 페이징, 관찰 상태를 갱신했습니다.
- AI 시장 브리핑의 명시적 v2 선택과 해외 ETF 테마 조건을 보강했습니다. 기존 v1 조회를 자동으로 다른 응답 계약으로 바꾸지 않습니다.
- 국내 ASCII 영숫자 상품 코드와 해외 상품 코드의 필요한 대소문자를 보존하도록 식별자 처리를 보강했습니다. WiseReport의 숫자 6자리 제한은 유지합니다.
- 리다이렉트 후속 요청 차단, 응답 크기 제한, 조기 연결 종료와 레거시 필수 표·헤더 누락 검사를 보강했습니다.
- 종목 필터가 적용되지 않는 일반 토론 요청은 호출 전에 거부하고 전용 종목 조회를 안내합니다. 확인된 404·500에는 조건에 맞는 안내를 추가하며, 자동 fallback이나 임의 정렬·테마 변경은 하지 않습니다.
- 리서치·해외뉴스·미국 섹터의 표본 페이징과 펀드 클래스의 비어 있지 않은 응답을 확인했습니다. 확인하지 못한 조건과 서버 실패는 [알려진 제한과 검증 범위](references/known-limitations.md)에 남겼습니다.

**검증:** [당시 머지 후 CI](https://github.com/dd3ok/naverstock-api-skill/actions/runs/34096382915)에서 당시 지원하던 Python 3.10~3.13의 각 256개 테스트가 통과했습니다. 현재 Python 지원 정책은 위 PR #14의 변경을 따릅니다. HTTP 성공, 상품·필터 일치, 페이징 완료, 수치 정확성은 별도 판정입니다.

## 이전 릴리스

아래 내용은 발행 당시 릴리스 노트를 요약한 것입니다. 전체 변경과 당시 검증 결과는 각 링크를 참고하세요.

| 버전 | 발행일(KST) | 주요 내용 |
| --- | --- | --- |
| [v1.0.0](https://github.com/dd3ok/naverstock-api-skill/releases/tag/v1.0.0) | 2026-07-17 | 첫 안정 릴리스. 국내외 종목·시장·가상자산·콘텐츠 조회 확장, 공개 인터페이스와 안전 범위 정리 |
| [v0.2.0](https://github.com/dd3ok/naverstock-api-skill/releases/tag/v0.2.0) | 2026-05-29 | 조회 스크립트·설치 안내·유지보수 체크리스트 확장, 반복 쿼리 인코딩과 출력 처리 수정 |
| [v0.1.0](https://github.com/dd3ok/naverstock-api-skill/releases/tag/v0.1.0) | 2026-04-27 | 공개 읽기 전용 API 문서·번들 스크립트·CI·MIT 라이선스 최초 제공 |
