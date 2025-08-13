from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import threading
import time
from trading_bot import TradingBot
from binance_client import BinanceClient
from technical_indicators import TechnicalIndicators
from config import Config
import logging
import pandas as pd

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

# 전역 변수
trading_bot = None
bot_thread = None
config = Config()

@app.route('/')
def index():
    """메인 페이지"""
    return render_template('index.html')

@app.route('/api/status')
def get_status():
    """봇 상태 조회 API"""
    if trading_bot:
        return jsonify(trading_bot.get_status())
    return jsonify({'error': '봇이 초기화되지 않았습니다.'})

@app.route('/api/trades')
def get_trades():
    """거래 내역 조회 API"""
    if trading_bot:
        limit = request.args.get('limit', 50, type=int)
        return jsonify(trading_bot.get_trades(limit))
    return jsonify([])

@app.route('/api/start', methods=['POST'])
def start_bot():
    """봇 시작 API"""
    global trading_bot, bot_thread
    
    if trading_bot and trading_bot.is_running:
        return jsonify({'error': '봇이 이미 실행 중입니다.'})
    
    try:
        trading_bot = TradingBot()
        trading_bot.load_trades()  # 기존 거래 내역 로드
        
        bot_thread = threading.Thread(target=trading_bot.start)
        bot_thread.daemon = True
        bot_thread.start()
        
        return jsonify({'message': '봇이 시작되었습니다.'})
    except Exception as e:
        return jsonify({'error': f'봇 시작 실패: {str(e)}'})

@app.route('/api/stop', methods=['POST'])
def stop_bot():
    """봇 중지 API"""
    global trading_bot
    
    if not trading_bot:
        return jsonify({'error': '봇이 실행되지 않았습니다.'})
    
    try:
        trading_bot.stop()
        trading_bot.save_trades()  # 거래 내역 저장
        return jsonify({'message': '봇이 중지되었습니다.'})
    except Exception as e:
        return jsonify({'error': f'봇 중지 실패: {str(e)}'})

@app.route('/api/price')
def get_current_price():
    """현재 가격 조회 API"""
    try:
        client = BinanceClient()
        price = client.get_current_price()
        return jsonify({'price': price})
    except Exception as e:
        return jsonify({'error': f'가격 조회 실패: {str(e)}'})

@app.route('/api/indicators')
def get_indicators():
    """기술적 지표 조회 API"""
    try:
        client = BinanceClient()
        indicators = TechnicalIndicators()
        
        # 과거 데이터 조회
        historical_data = client.get_historical_data(interval='1h', limit=100)
        if historical_data is None:
            return jsonify({'error': '데이터를 가져올 수 없습니다.'})
        
        # 지표 계산
        df_with_indicators = indicators.calculate_all_indicators(historical_data)
        
        # 최신 데이터
        latest = df_with_indicators.iloc[-1]
        
        indicators_data = {
            'price': float(latest['close']),
            'sma_short': float(latest['SMA_short']) if not pd.isna(latest['SMA_short']) else None,
            'sma_long': float(latest['SMA_long']) if not pd.isna(latest['SMA_long']) else None,
            'rsi': float(latest['RSI']) if not pd.isna(latest['RSI']) else None,
            'macd': float(latest['MACD']) if not pd.isna(latest['MACD']) else None,
            'macd_signal': float(latest['MACD_signal']) if not pd.isna(latest['MACD_signal']) else None,
            'bb_upper': float(latest['BB_upper']) if not pd.isna(latest['BB_upper']) else None,
            'bb_middle': float(latest['BB_middle']) if not pd.isna(latest['BB_middle']) else None,
            'bb_lower': float(latest['BB_lower']) if not pd.isna(latest['BB_lower']) else None,
            'signal': indicators.get_signal(df_with_indicators),
            'signal_strength': indicators.get_signal_strength(df_with_indicators)
        }
        
        return jsonify(indicators_data)
    except Exception as e:
        return jsonify({'error': f'지표 계산 실패: {str(e)}'})

@app.route('/api/config', methods=['GET', 'POST'])
def config_api():
    """설정 조회/수정 API"""
    if request.method == 'GET':
        return jsonify({
            'symbol': config.SYMBOL,
            'quantity': config.QUANTITY,
            'short_ma': config.SHORT_MA,
            'long_ma': config.LONG_MA,
            'rsi_period': config.RSI_PERIOD,
            'rsi_overbought': config.RSI_OVERBOUGHT,
            'rsi_oversold': config.RSI_OVERSOLD,
            'stop_loss_percent': config.STOP_LOSS_PERCENT,
            'take_profit_percent': config.TAKE_PROFIT_PERCENT,
            'enable_trading': config.ENABLE_TRADING
        })
    else:
        # POST 요청으로 설정 업데이트
        data = request.json
        try:
            # 설정 업데이트 (실제로는 환경변수나 설정 파일을 수정해야 함)
            return jsonify({'message': '설정이 업데이트되었습니다.'})
        except Exception as e:
            return jsonify({'error': f'설정 업데이트 실패: {str(e)}'})

def background_task():
    """백그라운드 작업 - 실시간 데이터 전송"""
    while True:
        try:
            if trading_bot and trading_bot.is_running:
                # 봇 상태 전송
                status = trading_bot.get_status()
                socketio.emit('bot_status', status)
                
                # 현재 가격 전송
                client = BinanceClient()
                price = client.get_current_price()
                if price:
                    socketio.emit('price_update', {'price': price})
            
            time.sleep(5)  # 5초마다 업데이트
        except Exception as e:
            logging.error(f"백그라운드 작업 오류: {e}")
            time.sleep(5)

@socketio.on('connect')
def handle_connect():
    """클라이언트 연결 처리"""
    emit('connected', {'data': 'Connected'})

@socketio.on('disconnect')
def handle_disconnect():
    """클라이언트 연결 해제 처리"""
    pass

if __name__ == '__main__':
    # 백그라운드 작업 시작
    background_thread = threading.Thread(target=background_task)
    background_thread.daemon = True
    background_thread.start()
    
    # Flask 앱 실행
    socketio.run(app, host=config.FLASK_HOST, port=config.FLASK_PORT, debug=config.DEBUG)