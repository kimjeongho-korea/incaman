import pandas as pd
import numpy as np
import ta
from config import Config

class TechnicalIndicators:
    def __init__(self):
        self.config = Config()
    
    def calculate_moving_averages(self, df):
        """이동평균 계산"""
        df = df.copy()
        
        # 단기 이동평균
        df['SMA_short'] = ta.trend.sma_indicator(df['close'], window=self.config.SHORT_MA)
        
        # 장기 이동평균
        df['SMA_long'] = ta.trend.sma_indicator(df['close'], window=self.config.LONG_MA)
        
        # 지수이동평균
        df['EMA_short'] = ta.trend.ema_indicator(df['close'], window=self.config.SHORT_MA)
        df['EMA_long'] = ta.trend.ema_indicator(df['close'], window=self.config.LONG_MA)
        
        return df
    
    def calculate_rsi(self, df):
        """RSI 계산"""
        df = df.copy()
        df['RSI'] = ta.momentum.rsi(df['close'], window=self.config.RSI_PERIOD)
        return df
    
    def calculate_macd(self, df):
        """MACD 계산"""
        df = df.copy()
        macd = ta.trend.MACD(df['close'])
        df['MACD'] = macd.macd()
        df['MACD_signal'] = macd.macd_signal()
        df['MACD_histogram'] = macd.macd_diff()
        return df
    
    def calculate_bollinger_bands(self, df, window=20, std_dev=2):
        """볼린저 밴드 계산"""
        df = df.copy()
        bb = ta.volatility.BollingerBands(df['close'], window=window, window_dev=std_dev)
        df['BB_upper'] = bb.bollinger_hband()
        df['BB_middle'] = bb.bollinger_mavg()
        df['BB_lower'] = bb.bollinger_lband()
        df['BB_width'] = bb.bollinger_wband()
        df['BB_percent'] = bb.bollinger_pband()
        return df
    
    def calculate_stochastic(self, df, k_window=14, d_window=3):
        """스토캐스틱 계산"""
        df = df.copy()
        stoch = ta.momentum.StochasticOscillator(df['high'], df['low'], df['close'], 
                                                window=k_window, smooth_window=d_window)
        df['Stoch_K'] = stoch.stoch()
        df['Stoch_D'] = stoch.stoch_signal()
        return df
    
    def calculate_all_indicators(self, df):
        """모든 기술적 지표 계산"""
        df = self.calculate_moving_averages(df)
        df = self.calculate_rsi(df)
        df = self.calculate_macd(df)
        df = self.calculate_bollinger_bands(df)
        df = self.calculate_stochastic(df)
        return df
    
    def get_signal(self, df):
        """매매 신호 생성"""
        if len(df) < self.config.LONG_MA:
            return 'HOLD'
        
        current = df.iloc[-1]
        prev = df.iloc[-2]
        
        # 이동평균 크로스오버 신호
        ma_signal = 'HOLD'
        if (current['SMA_short'] > current['SMA_long'] and 
            prev['SMA_short'] <= prev['SMA_long']):
            ma_signal = 'BUY'
        elif (current['SMA_short'] < current['SMA_long'] and 
              prev['SMA_short'] >= prev['SMA_long']):
            ma_signal = 'SELL'
        
        # RSI 신호
        rsi_signal = 'HOLD'
        if current['RSI'] < self.config.RSI_OVERSOLD:
            rsi_signal = 'BUY'
        elif current['RSI'] > self.config.RSI_OVERBOUGHT:
            rsi_signal = 'SELL'
        
        # MACD 신호
        macd_signal = 'HOLD'
        if (current['MACD'] > current['MACD_signal'] and 
            prev['MACD'] <= prev['MACD_signal']):
            macd_signal = 'BUY'
        elif (current['MACD'] < current['MACD_signal'] and 
              prev['MACD'] >= prev['MACD_signal']):
            macd_signal = 'SELL'
        
        # 볼린저 밴드 신호
        bb_signal = 'HOLD'
        if current['close'] < current['BB_lower']:
            bb_signal = 'BUY'
        elif current['close'] > current['BB_upper']:
            bb_signal = 'SELL'
        
        # 종합 신호 (간단한 투표 시스템)
        signals = [ma_signal, rsi_signal, macd_signal, bb_signal]
        buy_count = signals.count('BUY')
        sell_count = signals.count('SELL')
        
        if buy_count >= 2:
            return 'BUY'
        elif sell_count >= 2:
            return 'SELL'
        else:
            return 'HOLD'
    
    def get_signal_strength(self, df):
        """신호 강도 계산 (0-100)"""
        if len(df) < self.config.LONG_MA:
            return 0
        
        current = df.iloc[-1]
        
        # RSI 기반 강도
        rsi_strength = 0
        if current['RSI'] < 30:
            rsi_strength = (30 - current['RSI']) / 30 * 100
        elif current['RSI'] > 70:
            rsi_strength = (current['RSI'] - 70) / 30 * 100
        
        # 볼린저 밴드 기반 강도
        bb_strength = 0
        if current['BB_percent'] < 0.2:
            bb_strength = (0.2 - current['BB_percent']) / 0.2 * 100
        elif current['BB_percent'] > 0.8:
            bb_strength = (current['BB_percent'] - 0.8) / 0.2 * 100
        
        # 이동평균 기반 강도
        ma_strength = 0
        ma_diff = abs(current['SMA_short'] - current['SMA_long']) / current['SMA_long'] * 100
        ma_strength = min(ma_diff * 10, 100)
        
        # 종합 강도
        total_strength = (rsi_strength + bb_strength + ma_strength) / 3
        return min(total_strength, 100)