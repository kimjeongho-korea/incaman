#!/usr/bin/env python3
"""
비트코인 자동매매 봇 메인 실행 파일
"""

import argparse
import logging
import sys
from trading_bot import TradingBot
from web_interface import app, socketio
from config import Config

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def run_bot_only():
    """봇만 실행 (웹 인터페이스 없이)"""
    try:
        bot = TradingBot()
        bot.load_trades()  # 기존 거래 내역 로드
        
        logger.info("봇을 시작합니다...")
        logger.info("Ctrl+C를 눌러서 중지할 수 있습니다.")
        
        bot.start()
        
    except KeyboardInterrupt:
        logger.info("사용자에 의해 중단되었습니다.")
        if bot:
            bot.stop()
            bot.save_trades()
    except Exception as e:
        logger.error(f"봇 실행 중 오류 발생: {e}")

def run_web_interface():
    """웹 인터페이스 실행"""
    config = Config()
    logger.info(f"웹 인터페이스를 시작합니다: http://{config.FLASK_HOST}:{config.FLASK_PORT}")
    
    try:
        socketio.run(
            app, 
            host=config.FLASK_HOST, 
            port=config.FLASK_PORT, 
            debug=config.DEBUG
        )
    except Exception as e:
        logger.error(f"웹 인터페이스 실행 중 오류 발생: {e}")

def main():
    parser = argparse.ArgumentParser(description='비트코인 자동매매 봇')
    parser.add_argument(
        '--mode', 
        choices=['bot', 'web', 'both'], 
        default='web',
        help='실행 모드: bot(봇만), web(웹 인터페이스만), both(둘 다)'
    )
    parser.add_argument(
        '--config', 
        type=str, 
        help='설정 파일 경로'
    )
    
    args = parser.parse_args()
    
    logger.info("비트코인 자동매매 봇을 시작합니다...")
    logger.info(f"실행 모드: {args.mode}")
    
    if args.mode == 'bot':
        run_bot_only()
    elif args.mode == 'web':
        run_web_interface()
    elif args.mode == 'both':
        # 봇과 웹 인터페이스를 동시에 실행
        import threading
        
        # 봇을 백그라운드 스레드로 실행
        bot = TradingBot()
        bot.load_trades()
        
        bot_thread = threading.Thread(target=bot.start)
        bot_thread.daemon = True
        bot_thread.start()
        
        # 웹 인터페이스 실행
        run_web_interface()

if __name__ == '__main__':
    main()