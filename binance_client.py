import time
import requests
import pandas as pd
from binance.client import Client
from binance.exceptions import BinanceAPIException
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BinanceClient:
    def __init__(self):
        self.config = Config()
        self.client = None
        self.init_client()
    
    def init_client(self):
        """Binance 클라이언트 초기화"""
        try:
            if self.config.BINANCE_API_KEY and self.config.BINANCE_SECRET_KEY:
                self.client = Client(self.config.BINANCE_API_KEY, self.config.BINANCE_SECRET_KEY)
                logger.info("Binance 클라이언트 초기화 완료")
            else:
                logger.warning("API 키가 설정되지 않았습니다. 시뮬레이션 모드로 실행됩니다.")
                self.client = None
        except Exception as e:
            logger.error(f"Binance 클라이언트 초기화 실패: {e}")
            self.client = None
    
    def get_current_price(self, symbol=None):
        """현재 가격 조회"""
        if symbol is None:
            symbol = self.config.SYMBOL
        
        try:
            if self.client:
                ticker = self.client.get_symbol_ticker(symbol=symbol)
                return float(ticker['price'])
            else:
                # 시뮬레이션 모드: 공개 API 사용
                url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
                response = requests.get(url)
                data = response.json()
                return float(data['price'])
        except Exception as e:
            logger.error(f"가격 조회 실패: {e}")
            return None
    
    def get_historical_data(self, symbol=None, interval='1h', limit=100):
        """과거 데이터 조회"""
        if symbol is None:
            symbol = self.config.SYMBOL
        
        try:
            if self.client:
                klines = self.client.get_klines(
                    symbol=symbol,
                    interval=interval,
                    limit=limit
                )
            else:
                # 시뮬레이션 모드: 공개 API 사용
                url = f"https://api.binance.com/api/v3/klines"
                params = {
                    'symbol': symbol,
                    'interval': interval,
                    'limit': limit
                }
                response = requests.get(url, params=params)
                klines = response.json()
            
            df = pd.DataFrame(klines, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])
            
            # 데이터 타입 변환
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = pd.to_numeric(df[col])
            
            return df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
            
        except Exception as e:
            logger.error(f"과거 데이터 조회 실패: {e}")
            return None
    
    def place_order(self, side, quantity, price=None, order_type='MARKET'):
        """주문 실행"""
        if not self.config.ENABLE_TRADING:
            logger.info(f"시뮬레이션 주문: {side} {quantity} {self.config.SYMBOL}")
            return {
                'orderId': f"sim_{int(time.time())}",
                'status': 'FILLED',
                'side': side,
                'quantity': quantity,
                'price': self.get_current_price()
            }
        
        if not self.client:
            logger.error("실제 거래를 위해 API 키를 설정해주세요.")
            return None
        
        try:
            if order_type == 'MARKET':
                order = self.client.create_order(
                    symbol=self.config.SYMBOL,
                    side=side,
                    type=order_type,
                    quantity=quantity
                )
            else:
                order = self.client.create_order(
                    symbol=self.config.SYMBOL,
                    side=side,
                    type=order_type,
                    timeInForce='GTC',
                    quantity=quantity,
                    price=price
                )
            
            logger.info(f"주문 실행 완료: {order}")
            return order
            
        except BinanceAPIException as e:
            logger.error(f"주문 실행 실패: {e}")
            return None
    
    def get_account_info(self):
        """계정 정보 조회"""
        if not self.client:
            logger.warning("API 키가 설정되지 않아 계정 정보를 조회할 수 없습니다.")
            return None
        
        try:
            account = self.client.get_account()
            return account
        except Exception as e:
            logger.error(f"계정 정보 조회 실패: {e}")
            return None
    
    def get_balance(self, asset='USDT'):
        """잔고 조회"""
        account_info = self.get_account_info()
        if account_info:
            for balance in account_info['balances']:
                if balance['asset'] == asset:
                    return float(balance['free'])
        return 0.0