import pandas as pd
import numpy as np

class MarketState:
    BULLISH = 1
    BEARISH = -1

class StructureEngine:
    def __init__(self, right_bars=2):
        self.right_bars = right_bars

    def _find_bullish_ob(self, df, start_idx):
        """Kırılım bacağının başındaki (dibi oluşturan) son kırmızı mumu bulur"""
        for j in range(start_idx, max(0, start_idx-6), -1):
            if df['Close'].iloc[j] < df['Open'].iloc[j]: # Kırmızı Mum
                return df['High'].iloc[j], df['Low'].iloc[j]
        return df['High'].iloc[start_idx], df['Low'].iloc[start_idx]

    def _find_bearish_ob(self, df, start_idx):
        """Kırılım bacağının başındaki (tepeyi oluşturan) son yeşil mumu bulur"""
        for j in range(start_idx, max(0, start_idx-6), -1):
            if df['Close'].iloc[j] > df['Open'].iloc[j]: # Yeşil Mum
                return df['High'].iloc[j], df['Low'].iloc[j]
        return df['High'].iloc[start_idx], df['Low'].iloc[start_idx]

    def map_structure(self, df):
        print("[StructureEngine] Durum Makinesi (FSM) Hacim/FVG ve OB motoru ile haritalandırıyor...")
        
        df = df.copy()
        df['Event'] = "-"
        df['Strong_Low'] = np.nan
        df['Strong_High'] = np.nan
        df['Major_High'] = np.nan
        df['Major_Low'] = np.nan
        df['State'] = np.nan
        df['OB_High'] = np.nan
        df['OB_Low'] = np.nan
        df['PD_Zone'] = pd.Series(np.nan, index=df.index, dtype=object)
        
        has_fvg = 'Bullish_FVG' in df.columns and 'Bearish_FVG' in df.columns
        
        state = MarketState.BULLISH
        
        strong_low = df['Low'].iloc[0]
        strong_high = None
        major_high = None
        major_low = None
        
        candidate_high = df['High'].iloc[0]
        candidate_high_idx = 0
        candidate_low = df['Low'].iloc[0]
        candidate_low_idx = 0
        
        last_swing_low = None
        last_swing_high = None
        
        for i in range(self.right_bars, len(df)):
            high = df['High'].iloc[i]
            low = df['Low'].iloc[i]
            close = df['Close'].iloc[i]
            
            pivot_idx = i - self.right_bars
            if df['Pivot_Low'].iloc[pivot_idx]:
                last_swing_low = df['Low'].iloc[pivot_idx]
            if df['Pivot_High'].iloc[pivot_idx]:
                last_swing_high = df['High'].iloc[pivot_idx]

            if state == MarketState.BULLISH:
                if major_high is None: 
                    if high > candidate_high:
                        candidate_high = high
                        candidate_high_idx = i
                        candidate_low = low
                        candidate_low_idx = i
                    elif last_swing_low is not None and low < last_swing_low:
                        major_high = candidate_high
                        candidate_low = low
                        candidate_low_idx = i
                        df.loc[df.index[i], 'Event'] = "IDM_SWEEP"
                else: 
                    if low < candidate_low:
                        candidate_low = low
                        candidate_low_idx = i
                        
                    if close > major_high: 
                        if has_fvg:
                            valid_break = df['Bullish_FVG'].iloc[candidate_low_idx:i+1].any()
                        else:
                            valid_break = True
                            
                        if valid_break:
                            df.loc[df.index[i], 'Event'] = "BOS_UP"
                            ob_high, ob_low = self._find_bullish_ob(df, candidate_low_idx)
                            df.loc[df.index[i], 'OB_High'] = ob_high
                            df.loc[df.index[i], 'OB_Low'] = ob_low
                            
                            strong_low = candidate_low 
                            major_high = None
                            candidate_high = high
                            candidate_high_idx = i
                            last_swing_low = None
                        else:
                            df.loc[df.index[i], 'Event'] = "FAKE_BOS_UP"
                            major_high = None
                            candidate_high = high
                            candidate_high_idx = i
                            last_swing_low = None
                            
                    elif strong_low is not None and close < strong_low: 
                        if has_fvg:
                            valid_break = df['Bearish_FVG'].iloc[candidate_high_idx:i+1].any()
                        else:
                            valid_break = True
                            
                        if valid_break:
                            df.loc[df.index[i], 'Event'] = "CHoCH_DOWN"
                            ob_high, ob_low = self._find_bearish_ob(df, candidate_high_idx)
                            df.loc[df.index[i], 'OB_High'] = ob_high
                            df.loc[df.index[i], 'OB_Low'] = ob_low
                            
                            state = MarketState.BEARISH
                            strong_high = candidate_high 
                            strong_low = None
                            major_low = None
                            candidate_low = low
                            candidate_low_idx = i
                            last_swing_high = None
                        else:
                            df.loc[df.index[i], 'Event'] = "FAKE_CHoCH_DOWN"
                            strong_low = low 
                            candidate_low = low
                            candidate_low_idx = i

            elif state == MarketState.BEARISH:
                if major_low is None: 
                    if low < candidate_low:
                        candidate_low = low
                        candidate_low_idx = i
                        candidate_high = high
                        candidate_high_idx = i
                    elif last_swing_high is not None and high > last_swing_high:
                        major_low = candidate_low
                        candidate_high = high
                        candidate_high_idx = i
                        df.loc[df.index[i], 'Event'] = "IDM_SWEEP"
                else: 
                    if high > candidate_high:
                        candidate_high = high
                        candidate_high_idx = i
                        
                    if close < major_low: 
                        if has_fvg:
                            valid_break = df['Bearish_FVG'].iloc[candidate_high_idx:i+1].any()
                        else:
                            valid_break = True
                            
                        if valid_break:
                            df.loc[df.index[i], 'Event'] = "BOS_DOWN"
                            ob_high, ob_low = self._find_bearish_ob(df, candidate_high_idx)
                            df.loc[df.index[i], 'OB_High'] = ob_high
                            df.loc[df.index[i], 'OB_Low'] = ob_low
                            
                            strong_high = candidate_high 
                            major_low = None
                            candidate_low = low
                            candidate_low_idx = i
                            last_swing_high = None
                        else:
                            df.loc[df.index[i], 'Event'] = "FAKE_BOS_DOWN"
                            major_low = None
                            candidate_low = low
                            candidate_low_idx = i
                            last_swing_high = None
                            
                    elif strong_high is not None and close > strong_high: 
                        if has_fvg:
                            valid_break = df['Bullish_FVG'].iloc[candidate_low_idx:i+1].any()
                        else:
                            valid_break = True
                            
                        if valid_break:
                            df.loc[df.index[i], 'Event'] = "CHoCH_UP"
                            ob_high, ob_low = self._find_bullish_ob(df, candidate_low_idx)
                            df.loc[df.index[i], 'OB_High'] = ob_high
                            df.loc[df.index[i], 'OB_Low'] = ob_low
                            
                            state = MarketState.BULLISH
                            strong_low = candidate_low 
                            strong_high = None
                            major_high = None
                            candidate_high = high
                            candidate_high_idx = i
                            last_swing_low = None
                        else:
                            df.loc[df.index[i], 'Event'] = "FAKE_CHoCH_UP"
                            strong_high = high 
                            candidate_high = high
                            candidate_high_idx = i
            
            df.loc[df.index[i], 'Strong_Low'] = strong_low
            df.loc[df.index[i], 'Strong_High'] = strong_high
            df.loc[df.index[i], 'Major_High'] = major_high
            df.loc[df.index[i], 'Major_Low'] = major_low
            df.loc[df.index[i], 'State'] = state
            
            # Dealing Range & Premium/Discount Analizi
            mh = major_high if major_high is not None else last_swing_high
            ml = major_low if major_low is not None else last_swing_low
            
            if mh is not None and ml is not None:
                eq = (mh + ml) / 2
                df.loc[df.index[i], 'PD_Zone'] = "PREMIUM" if close > eq else "DISCOUNT"
            
        return df
