import pandas as pd
import numpy as np

class LiquidityEngine:
    @staticmethod
    def map_liquidity(df):
        """
        Piyasadaki kurumsal para izlerini (Fair Value Gaps - FVG) vektörel olarak tespit eder
        ve bu boşlukların dolup dolmadığını (Mitigation) takip ederek aktif POI alanlarını işaretler.
        """
        print("[LiquidityEngine] Kurumsal dengesizlik (FVG) ve POI analizleri yapılıyor...")
        df = df.copy()
        
        # Mum 1: 2 bar önceki mum (shift(2))
        # Mum 3: Güncel mum
        high_1 = df['High'].shift(2)
        low_1 = df['Low'].shift(2)
        low_3 = df['Low']
        high_3 = df['High']
        
        # Basit FVG Tespiti
        df['Bullish_FVG'] = (low_3 > high_1)
        df['Bearish_FVG'] = (high_3 < low_1)
        df['FVG_Size'] = np.where(df['Bullish_FVG'], low_3 - high_1, 
                         np.where(df['Bearish_FVG'], low_1 - high_3, 0.0))
                         
        # POI Takibi (Aktif FVG'lerin Sınırları)
        df['POI_Bullish_Top'] = np.nan
        df['POI_Bullish_Bottom'] = np.nan
        df['POI_Bearish_Top'] = np.nan
        df['POI_Bearish_Bottom'] = np.nan
        
        active_bullish_top = np.nan
        active_bullish_bottom = np.nan
        active_bearish_top = np.nan
        active_bearish_bottom = np.nan
        
        for i in range(2, len(df)):
            if df['Bullish_FVG'].iloc[i]:
                active_bullish_top = df['Low'].iloc[i]
                active_bullish_bottom = df['High'].iloc[i-2]
            
            if df['Bearish_FVG'].iloc[i]:
                active_bearish_bottom = df['High'].iloc[i]
                active_bearish_top = df['Low'].iloc[i-2]
                
            # Basit Mitigation (FVG Doldu mu?)
            if not np.isnan(active_bullish_top) and df['Low'].iloc[i] < active_bullish_bottom:
                active_bullish_top = np.nan
                active_bullish_bottom = np.nan
                
            if not np.isnan(active_bearish_bottom) and df['High'].iloc[i] > active_bearish_top:
                active_bearish_top = np.nan
                active_bearish_bottom = np.nan
                
            df.loc[df.index[i], 'POI_Bullish_Top'] = active_bullish_top
            df.loc[df.index[i], 'POI_Bullish_Bottom'] = active_bullish_bottom
            df.loc[df.index[i], 'POI_Bearish_Top'] = active_bearish_top
            df.loc[df.index[i], 'POI_Bearish_Bottom'] = active_bearish_bottom
            
        return df
