import numpy as np
import pandas as pd

class AIPreprocessor:
    def __init__(self, window_size=60):
        self.window_size = window_size

    def preprocess_features(self, df):
        """
        Ham veri çerçevesini (df) makine öğrenmesine (LSTM/RL) uygun özelliklere dönüştürür.
        """
        print("[AIPreprocessor] Feature Engineering (Özellik Çıkarımı) işlemleri başlatıldı...")
        df = df.copy()

        # 1. Price Normalization (Returns)
        df['Return_PCT'] = df['Close'].pct_change()
        df['High_PCT'] = (df['High'] - df['Close'].shift(1)) / df['Close'].shift(1)
        df['Low_PCT'] = (df['Low'] - df['Close'].shift(1)) / df['Close'].shift(1)
        
        # 2. Cyclical Time Encoding (Sin/Cos)
        hour = df.index.hour
        minute = df.index.minute
        time_in_minutes = hour * 60 + minute
        max_minutes = 24 * 60
        
        df['Time_Sin'] = np.sin(2 * np.pi * time_in_minutes / max_minutes)
        df['Time_Cos'] = np.cos(2 * np.pi * time_in_minutes / max_minutes)
        
        # 3. Liquidity Distance
        # O anki fiyatın Major High/Low seviyelerine uzaklığı (Likidite havuzları)
        if 'Major_High' in df.columns and 'Major_Low' in df.columns:
            df['Dist_to_Major_High_PCT'] = (df['Major_High'] - df['Close']) / df['Close']
            df['Dist_to_Major_Low_PCT'] = (df['Close'] - df['Major_Low']) / df['Close']
            df['Dist_to_Major_High_PCT'] = df['Dist_to_Major_High_PCT'].fillna(0)
            df['Dist_to_Major_Low_PCT'] = df['Dist_to_Major_Low_PCT'].fillna(0)
        else:
            df['Dist_to_Major_High_PCT'] = 0.0
            df['Dist_to_Major_Low_PCT'] = 0.0

        # FVG varsa Normalize et
        if 'FVG_Size' in df.columns:
            df['FVG_Size_Norm'] = df['FVG_Size'] / df['Close']

        # Hatalı/Eksik verileri temizle
        df = df.replace([np.inf, -np.inf], np.nan)
        df = df.fillna(0)
        
        return df

    def create_tensors(self, df, trades):
        """
        Oluşturulan işlemlere (trades) göre 3D tensör (X) ve hedef dizisi (y) oluşturur.
        X shape: (Num_Trades, Window_Size, Num_Features)
        y shape: (Num_Trades,)
        """
        print(f"[AIPreprocessor] {len(trades)} işlem için {self.window_size} mumluk 3 Boyutlu Tensör (Sliding Window) üretiliyor...")
        
        # Kullanılacak sayısal Feature'lar
        feature_cols = ['Return_PCT', 'High_PCT', 'Low_PCT', 'Time_Sin', 'Time_Cos', 
                        'Dist_to_Major_High_PCT', 'Dist_to_Major_Low_PCT']
        
        if 'FVG_Size_Norm' in df.columns:
            feature_cols.append('FVG_Size_Norm')
            
        X = []
        y = []
        
        df_times = list(df.index)
        
        for trade in trades:
            entry_time = trade['mitigation_time']
            if entry_time not in df.index:
                continue
                
            idx_pos = df_times.index(entry_time)
            
            # Geçmiş (T) mum yoksa atla (Pencereyi dolduramaz)
            if idx_pos < self.window_size:
                continue
                
            # T=60 mumluk pencereyi çek
            window_df = df.iloc[idx_pos - self.window_size : idx_pos]
            window_values = window_df[feature_cols].values
            
            # Label (Etiket) - Paradigm Shift
            label = 1 if trade['status'] == 'WIN' else 0
            
            X.append(window_values)
            y.append(label)
            
        X = np.array(X)
        y = np.array(y)
        
        print(f"[AIPreprocessor] Tensörler Hazır -> X shape: {X.shape}, y shape: {y.shape}")
        return X, y
