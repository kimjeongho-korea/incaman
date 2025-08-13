import time
import json
import logging
from datetime import datetime
from binance_client import BinanceClient
from technical_indicators import TechnicalIndicators
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TradingBot:
    def __init__(self):
        self.config = Config()
        self.binance_client = BinanceClient()
        self.indicators = TechnicalIndicators()
        self.position = None  # 현재 포지션
        self.trades = []      # 거래 내역
        self.is_running = False
        
        # 포지션 정보
        self.entry_price = None
        self.entry_time = None
        self.quantity = None
        
        # 손익 관리
        self.total_pnl = 0.0
        self.win_count = 0
        self.loss_count = 0
        
        logger.info("거래 봇 초기화 완료")
    
    def start(self):
        """거래 봇 시작"""
        self.is_running = True
        logger.info("거래 봇 시작")
        
        while self.is_running:
            try:
                self.run_trading_cycle()
                time.sleep(60)  # 1분마다 체크
            except KeyboardInterrupt:
                logger.info("사용자에 의해 중단됨")
                break
            except Exception as e:
                logger.error(f"거래 봇 오류: {e}")
                time.sleep(60)
    
    def stop(self):
        """거래 봇 중지"""
        self.is_running = False
        logger.info("거래 봇 중지")
    
    def run_trading_cycle(self):
        """거래 사이클 실행"""
        # 현재 가격 조회
        current_price = self.binance_client.get_current_price()
        if not current_price:
            logger.error("현재 가격을 가져올 수 없습니다.")
            return
        
        # 과거 데이터 조회
        historical_data = self.binance_client.get_historical_data(interval='1h', limit=100)
        if historical_data is None:
            logger.error("과거 데이터를 가져올 수 없습니다.")
            return
        
        # 기술적 지표 계산
        df_with_indicators = self.indicators.calculate_all_indicators(historical_data)
        
        # 매매 신호 생성
        signal = self.indicators.get_signal(df_with_indicators)
        signal_strength = self.indicators.get_signal_strength(df_with_indicators)
        
        logger.info(f"현재 가격: {current_price}, 신호: {signal}, 강도: {signal_strength:.2f}")
        
        # 포지션 관리
        if self.position is None:
            # 포지션이 없을 때
            if signal == 'BUY' and signal_strength > 30:
                self.open_position(current_price)
        else:
            # 포지션이 있을 때
            self.manage_position(current_price, signal, signal_strength)
    
    def open_position(self, price):
        """포지션 오픈"""
        try:
            quantity = self.config.QUANTITY
            
            # 잔고 확인 (실제 거래 시)
            if self.config.ENABLE_TRADING:
                balance = self.binance_client.get_balance('USDT')
                if balance < price * quantity:
                    logger.warning(f"잔고 부족: {balance} USDT")
                    return
            
            # 매수 주문
            order = self.binance_client.place_order('BUY', quantity)
            if order:
                self.position = 'LONG'
                self.entry_price = price
                self.entry_time = datetime.now()
                self.quantity = quantity
                
                trade_info = {
                    'type': 'BUY',
                    'price': price,
                    'quantity': quantity,
                    'time': self.entry_time,
                    'order_id': order.get('orderId', 'unknown')
                }
                self.trades.append(trade_info)
                
                logger.info(f"포지션 오픈: {price}에 {quantity} BTC 매수")
            else:
                logger.error("매수 주문 실패")
                
        except Exception as e:
            logger.error(f"포지션 오픈 실패: {e}")
    
    def close_position(self, price, reason='SIGNAL'):
        """포지션 클로즈"""
        try:
            if self.position is None:
                return
            
            # 매도 주문
            order = self.binance_client.place_order('SELL', self.quantity)
            if order:
                # 손익 계산
                pnl = (price - self.entry_price) * self.quantity
                pnl_percent = (price - self.entry_price) / self.entry_price * 100
                
                self.total_pnl += pnl
                if pnl > 0:
                    self.win_count += 1
                else:
                    self.loss_count += 1
                
                trade_info = {
                    'type': 'SELL',
                    'price': price,
                    'quantity': self.quantity,
                    'time': datetime.now(),
                    'order_id': order.get('orderId', 'unknown'),
                    'pnl': pnl,
                    'pnl_percent': pnl_percent,
                    'reason': reason
                }
                self.trades.append(trade_info)
                
                logger.info(f"포지션 클로즈: {price}에 {self.quantity} BTC 매도, PnL: {pnl:.2f} USDT ({pnl_percent:.2f}%)")
                
                # 포지션 정보 초기화
                self.position = None
                self.entry_price = None
                self.entry_time = None
                self.quantity = None
            else:
                logger.error("매도 주문 실패")
                
        except Exception as e:
            logger.error(f"포지션 클로즈 실패: {e}")
    
    def manage_position(self, current_price, signal, signal_strength):
        """포지션 관리"""
        if self.position is None:
            return
        
        # 손절/익절 체크
        price_change_percent = (current_price - self.entry_price) / self.entry_price * 100
        
        # 손절
        if price_change_percent <= -self.config.STOP_LOSS_PERCENT:
            logger.info(f"손절 실행: {price_change_percent:.2f}%")
            self.close_position(current_price, 'STOP_LOSS')
            return
        
        # 익절
        if price_change_percent >= self.config.TAKE_PROFIT_PERCENT:
            logger.info(f"익절 실행: {price_change_percent:.2f}%")
            self.close_position(current_price, 'TAKE_PROFIT')
            return
        
        # 신호에 따른 매도
        if signal == 'SELL' and signal_strength > 40:
            logger.info(f"매도 신호로 포지션 클로즈: {signal_strength:.2f}")
            self.close_position(current_price, 'SIGNAL')
    
    def get_status(self):
        """봇 상태 조회"""
        current_price = self.binance_client.get_current_price()
        
        status = {
            'is_running': self.is_running,
            'current_price': current_price,
            'position': self.position,
            'entry_price': self.entry_price,
            'entry_time': self.entry_time.isoformat() if self.entry_time else None,
            'quantity': self.quantity,
            'total_pnl': self.total_pnl,
            'win_count': self.win_count,
            'loss_count': self.loss_count,
            'total_trades': len(self.trades),
            'win_rate': (self.win_count / (self.win_count + self.loss_count) * 100) if (self.win_count + self.loss_count) > 0 else 0
        }
        
        # 현재 포지션의 손익 계산
        if self.position and current_price and self.entry_price:
            current_pnl = (current_price - self.entry_price) * self.quantity
            current_pnl_percent = (current_price - self.entry_price) / self.entry_price * 100
            status['current_pnl'] = current_pnl
            status['current_pnl_percent'] = current_pnl_percent
        
        return status
    
    def get_trades(self, limit=50):
        """거래 내역 조회"""
        return self.trades[-limit:] if self.trades else []
    
    def save_trades(self, filename='trades.json'):
        """거래 내역 저장"""
        try:
            trades_data = []
            for trade in self.trades:
                trade_copy = trade.copy()
                if 'time' in trade_copy:
                    trade_copy['time'] = trade_copy['time'].isoformat()
                trades_data.append(trade_copy)
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(trades_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"거래 내역 저장 완료: {filename}")
        except Exception as e:
            logger.error(f"거래 내역 저장 실패: {e}")
    
    def load_trades(self, filename='trades.json'):
        """거래 내역 로드"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                trades_data = json.load(f)
            
            for trade in trades_data:
                if 'time' in trade:
                    trade['time'] = datetime.fromisoformat(trade['time'])
                self.trades.append(trade)
            
            logger.info(f"거래 내역 로드 완료: {len(trades_data)}개")
        except FileNotFoundError:
            logger.info("저장된 거래 내역이 없습니다.")
        except Exception as e:
            logger.error(f"거래 내역 로드 실패: {e}")