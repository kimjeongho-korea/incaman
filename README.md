# 비트코인 자동매매 봇 (SMA 크로스오버)

간단한 이동평균선(SMA) 크로스오버 전략으로 동작하는 비트코인 자동매매 예제입니다. 기본값은 드라이런(DRY_RUN=true)으로, 실제 주문 없이 신호와 가상 체결만 출력합니다.

## 빠른 시작

1) 의존성 설치

```bash
python -m pip install -r requirements.txt
```

2) 환경 변수 파일 생성

```bash
cp .env.example .env
# 필요시 .env 수정 (EXCHANGE, SYMBOL, TIMEFRAME 등)
```

3) 드라이런 실행 (1회)

```bash
python main.py --once
```

4) 루프 실행 (연속)

```bash
python main.py
```

## 환경 변수(.env)
- EXCHANGE: 기본 `binance`
- SYMBOL: 기본 `BTC/USDT`
- TIMEFRAME: 기본 `1m` (예: 1m, 5m, 15m, 1h)
- FAST_SMA / SLOW_SMA: 기본 10 / 20
- LIMIT_CANDLES: 캔들 수집 개수, 기본 200
- POSITION_SIZE_USDT: 1회 주문 기준 USDT 금액, 기본 50
- RISK_PER_TRADE: 리스크 퍼센트(예제에서는 미사용), 기본 0.01
- DRY_RUN: 기본 true (실주문 미수행)
- USE_TESTNET: 기본 false (일부 거래소만 지원). DRY_RUN=false일 때만 의미 있음
- API_KEY / API_SECRET: 실제 주문 시 필요 (DRY_RUN=false)

## 전략
- SMA 크로스오버: 빠른선이 느린선을 상향 돌파 시 매수, 하향 돌파 시 매도 신호
- 예제 목적의 최소 구현이며, 포지션 관리/손절/레버리지 등은 포함하지 않았습니다.

## 주의사항
- 본 코드는 교육용 예제입니다. 실거래 손실에 대해 책임지지 않습니다.
- DRY_RUN=false로 변경 전, 반드시 소액/테스트 환경에서 충분히 검증하세요.