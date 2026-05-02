import pandas as pd

class PivotEngine:
    @staticmethod
    def add_pivots(df, left_bars=2, right_bars=2):
        """
        Pandas rolling window kullanarak son derece hızlı fraktal (pivot) tespiti yapar.
        left_bars ve right_bars parametreleri ile "Trader Gözünün" çözünürlüğü ayarlanır.
        """
        df = df.copy()
        
        window_size = left_bars + right_bars + 1
        
        # Center=True ile ortadaki mumun çevresindeki max/min değerlere bakılır
        rolling_max = df['High'].rolling(window=window_size, center=True).max()
        rolling_min = df['Low'].rolling(window=window_size, center=True).min()
        
        # Eğer ortadaki mumun High değeri o pencerenin Max değeri ise, bu bir Pivot_High'dır.
        df['Pivot_High'] = (df['High'] == rolling_max) & (df['High'].notna())
        
        # Eğer ortadaki mumun Low değeri o pencerenin Min değeri ise, bu bir Pivot_Low'dur.
        df['Pivot_Low'] = (df['Low'] == rolling_min) & (df['Low'].notna())
        
        return df
