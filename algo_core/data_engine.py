import pandas as pd
import os

class DataEngine:
    def __init__(self, file_path):
        self.file_path = file_path
        self.raw_data = None
        self.mtf_data = {}
        
    def load_data(self):
        if not os.path.exists(self.file_path):
            raise FileNotFoundError(f"Veri dosyası bulunamadı: {self.file_path}")
            
        print("[DataEngine] Ham M1 verisi yükleniyor...")
        df = pd.read_csv(self.file_path, sep=',', header=None)
        df.columns = ['Date', 'Time', 'Open', 'High', 'Low', 'Close', 'Vol']
        df['Datetime'] = pd.to_datetime(df['Date'] + ' ' + df['Time'])
        df.drop(['Date', 'Time'], axis=1, inplace=True)
        df.set_index('Datetime', inplace=True)
        df.dropna(inplace=True)
        self.raw_data = df
        return df
        
    def generate_mtf(self, timeframes=['15min', '1h', '4h']):
        """
        Ham veriyi belirlenen zaman dilimlerine (MTF) çevirir.
        """
        if self.raw_data is None:
            self.load_data()
            
        print("[DataEngine] Çoklu Zaman Dilimi (MTF) Matrisi Oluşturuluyor...")
        for tf in timeframes:
            # Pandas kuralı: 15min, 1h, 4h
            resampled = self.raw_data.resample(tf).agg({
                'Open': 'first',
                'High': 'max',
                'Low': 'min',
                'Close': 'last',
                'Vol': 'sum'
            }).dropna()
            self.mtf_data[tf] = resampled
            print(f"  └─> {tf} verisi hazır. (Satır: {len(resampled)})")
            
        return self.mtf_data
