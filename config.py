import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Binance API 설정
    BINANCE_API_KEY = os.getenv('BINANCE_API_KEY', '')
    BINANCE_SECRET_KEY = os.getenv('BINANCE_SECRET_KEY', '')
    
    # 거래 설정
    SYMBOL = 'BTCUSDT'  # 거래 페어
    QUANTITY = 0.001    # 거래 수량 (BTC)
    
    # 기술적 지표 설정
    SHORT_MA = 10       # 단기 이동평균
    LONG_MA = 30        # 장기 이동평균
    RSI_PERIOD = 14     # RSI 기간
    RSI_OVERBOUGHT = 70 # RSI 과매수 기준
    RSI_OVERSOLD = 30   # RSI 과매도 기준
    
    # 거래 전략 설정
    ENABLE_TRADING = False  # 실제 거래 활성화 여부 (False = 시뮬레이션)
    STOP_LOSS_PERCENT = 2.0  # 손절 비율 (%)
    TAKE_PROFIT_PERCENT = 3.0  # 익절 비율 (%)
    
    # 웹 인터페이스 설정
    FLASK_HOST = '0.0.0.0'
    FLASK_PORT = 5000
    DEBUG = True