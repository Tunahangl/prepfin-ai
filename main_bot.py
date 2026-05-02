import os
import pandas as pd
from algo_core.data_engine import DataEngine
from algo_core.dynamic_pivot import PivotEngine
from algo_core.structure_engine import StructureEngine, MarketState
from algo_core.liquidity_engine import LiquidityEngine
from algo_core.trade_engine import TradeEngine
from algo_core.ai_preprocessor import AIPreprocessor

def main():
    print("="*60)
    print(" 🚀 KURUMSAL 'HARD' ALGO-TRADING MOTORU (SCALPING VİTESİ) ")
    print("="*60)
    
    # 1. Veri Motoru
    hedef_dosya = os.path.join("data", "DAT_MT_EURUSD_M1_2025.csv")
    data_engine = DataEngine(hedef_dosya)
    mtf_matrisi = data_engine.generate_mtf(['5min', '15min', '1h'])
    
    # --- YÜKSEK ZAMAN DİLİMİ (HTF - 1H) ANALİZİ (DEALING RANGE) ---
    print("\n[MainBot] 1 Saatlik (1H) HTF Premium/Discount Analizi Yapılıyor...")
    df_1h = mtf_matrisi['1h']
    df_1h = PivotEngine.add_pivots(df_1h, left_bars=3, right_bars=3)
    df_1h = LiquidityEngine.map_liquidity(df_1h)
    struct_1h = StructureEngine(right_bars=3)
    df_1h = struct_1h.map_structure(df_1h)
    
    htf_1h_pd = df_1h[['PD_Zone']].rename(columns={'PD_Zone': 'HTF_1H_PD'})
    htf_1h_pd_shifted = htf_1h_pd.shift(1)
    
    # --- ANA ZAMAN DİLİMİ (MAIN TF - 15M) ANALİZİ (TREND) ---
    print("[MainBot] 15 Dakikalık (15M) Ana Trend Analizi Yapılıyor...")
    df_15m = mtf_matrisi['15min']
    df_15m = PivotEngine.add_pivots(df_15m, left_bars=3, right_bars=3)
    df_15m = LiquidityEngine.map_liquidity(df_15m)
    struct_15m = StructureEngine(right_bars=3)
    df_15m = struct_15m.map_structure(df_15m)
    
    htf_15m_state = df_15m[['State']].rename(columns={'State': 'HTF_State'})
    htf_15m_state_shifted = htf_15m_state.shift(1)
    
    # --- İŞLEM ZAMAN DİLİMİ (LTF - 5M) ANALİZİ (TETİKÇİ) ---
    print("[MainBot] 5 Dakikalık (5M) İşlem Çerçevesi Analiz Ediliyor...")
    df_5m = mtf_matrisi['5min']
    df_5m = PivotEngine.add_pivots(df_5m, left_bars=3, right_bars=3)
    df_5m = LiquidityEngine.map_liquidity(df_5m)
    struct_5m = StructureEngine(right_bars=3)
    df_5m = struct_5m.map_structure(df_5m)
    
    # --- MTF KİLİTLENMESİ (İKİLİ KİLİT) ---
    print("[MainBot] 5M İşlem sinyalleri 1H PD ve 15M Trend ile kilitleniyor (merge_asof)...")
    df_5m = pd.merge_asof(df_5m.sort_index(), htf_1h_pd_shifted.sort_index(), left_index=True, right_index=True, direction='backward')
    df_5m = pd.merge_asof(df_5m.sort_index(), htf_15m_state_shifted.sort_index(), left_index=True, right_index=True, direction='backward')
    
    # 4. Çıktıları Göster
    print("\n" + "="*80)
    print(" 📊 PİYASA YAPI RAPORU & PRO-TREND FİLTRESİ (Son 40 Olay)")
    print("="*80)
    
    events = df_5m[df_5m['Event'] != "-"]
    son_40_olay = events.tail(40)
    
    for idx, row in son_40_olay.iterrows():
        event_type = row['Event']
        zaman = idx.strftime('%Y-%m-%d %H:%M')
        
        htf_trend_name = "YÜKSELİŞ" if row['HTF_State'] == MarketState.BULLISH else "DÜŞÜŞ"
        
        if event_type == "IDM_SWEEP":
            print(f"[{zaman}] 🎣 IDM (Tuzak) ALINDI -> Aday Tepe/Dip Mühürlendi! (15M Trend: {htf_trend_name})")
        
        elif event_type == "BOS_UP":
            ob_info = f"[OB: {row['OB_Low']:.5f} - {row['OB_High']:.5f}]"
            if row['HTF_State'] == MarketState.BULLISH:
                print(f"[{zaman}] 🔥 BOS_UP (PRO-TREND) -> Yükseliş Devam Ediyor. {ob_info}")
            else:
                print(f"[{zaman}] ⚠️ BOS_UP (COUNTER-TREND) -> 15M Trendi DÜŞÜŞ! İşlem İptal.")
                
        elif event_type == "BOS_DOWN":
            ob_info = f"[OB: {row['OB_Low']:.5f} - {row['OB_High']:.5f}]"
            if row['HTF_State'] == MarketState.BEARISH:
                print(f"[{zaman}] 🩸 BOS_DOWN (PRO-TREND) -> Düşüş Devam Ediyor. {ob_info}")
            else:
                print(f"[{zaman}] ⚠️ BOS_DOWN (COUNTER-TREND) -> 15M Trendi YÜKSELİŞ! İşlem İptal.")
                
        elif event_type == "CHoCH_UP":
            ob_info = f"[OB: {row['OB_Low']:.5f} - {row['OB_High']:.5f}]"
            if row['HTF_State'] == MarketState.BULLISH:
                print(f"[{zaman}] 🚀 CHoCH_UP (PRO-TREND) -> Ana Trend Dönüşü Başladı! {ob_info}")
            else:
                print(f"[{zaman}] ⚠️ CHoCH_UP (COUNTER-TREND) -> 15M Hala DÜŞÜŞ. İşlem İPTAL.")
                
        elif event_type == "CHoCH_DOWN":
            ob_info = f"[OB: {row['OB_Low']:.5f} - {row['OB_High']:.5f}]"
            if row['HTF_State'] == MarketState.BEARISH:
                print(f"[{zaman}] 🚨 CHoCH_DOWN (PRO-TREND) -> Ana Trend Dönüşü Başladı! {ob_info}")
            else:
                print(f"[{zaman}] ⚠️ CHoCH_DOWN (COUNTER-TREND) -> 15M Hala YÜKSELİŞ. İşlem İPTAL.")
                
        elif "FAKE_BOS" in event_type:
            print(f"[{zaman}] 🗑️ FAKEOUT -> Fiyat direnci kırdı ama 5M FVG yok! (Tuzak)")
        elif "FAKE_CHoCH" in event_type:
            print(f"[{zaman}] 🗑️ FAKEOUT -> Fiyat desteği kırdı ama 5M FVG yok! (Tuzak)")

    fvg_bullish = df_5m[df_5m['Bullish_FVG'] == True]
    fvg_bearish = df_5m[df_5m['Bearish_FVG'] == True]
    print(f"\n📊 TOPLAM 5M FVG (Boşluk) SAYISI: {len(fvg_bullish)} Yükseliş / {len(fvg_bearish)} Düşüş")

    # --- AŞAMA 15: OTOMATİK TRADE SİMÜLASYONU (TETİĞE BASMA) ---
    print("\n" + "="*80)
    print(" 🎯 AŞAMA 15: OTOMATİK TRADE SİMÜLASYONU (1:3 R/R KARNESİ)")
    print("="*80)
    
    trade_engine = TradeEngine()
    rapor = trade_engine.run_simulation(df_5m)
    
    print(f"\n📊 TOPLAM İŞLEM (Tetiklenen) : {rapor['total_trades']}")
    print(f"✅ KAZANAN (WIN)             : {rapor['wins']} (Kâr: +{rapor['wins']*3}R)")
    print(f"❌ KAYBEDEN (LOSS)           : {rapor['losses']} (Zarar: -{rapor['losses']}R)")
    print(f"📈 WIN RATE                  : %{rapor['win_rate']:.2f}")
    print(f"💰 TOPLAM NET KÂR (PnL)      : {rapor['total_r']}R")
    
    if rapor['total_trades'] > 0:
        print("\n📝 SON 5 İŞLEM ÖZETİ:")
        for t in rapor['all_trades'][-5:]:
            durum_ikon = "🟢" if t['status'] == 'WIN' else "🔴"
            print(f"[{t['mitigation_time'].strftime('%Y-%m-%d %H:%M')}] {durum_ikon} {t['type']} | Giriş: {t['entry_price']:.5f} | Çıkış: {t['close_time'].strftime('%Y-%m-%d %H:%M')} | Sonuç: {t['pnl']}R")
            
        # --- AŞAMA 17: RL DATA EXPORT (YAPAY ZEKA VERİ SETİ) ---
        print("\n[Data Pipeline] Yapay Zeka (RL) eğitim veri seti oluşturuluyor...")
        ai_data = []
        for t in rapor['all_trades']:
            ai_data.append({
                'Entry_Time': t['mitigation_time'],
                'Close_Time': t['close_time'],
                'Type': t['type'],
                'State_1H_PD': t['state_1h_pd'],
                'State_15M_Trend': t['state_15m_trend'],
                'State_5M_Event': t['state_5m_event'],
                'FVG_Size': round(t.get('fvg_size', 0), 5),
                'Risk_Pips': round(t.get('risk_pips', 0), 5),
                'Result_Status': t['status'],
                'Result_PnL_R': t['pnl']
            })
            
        df_ai = pd.DataFrame(ai_data)
        out_path = os.path.join("data", "rl_dataset_v1.csv")
        df_ai.to_csv(out_path, index=False)
        print(f"✅ Başarılı! Toplam {len(df_ai)} satırlık RL eğitim verisi '{out_path}' dosyasına kaydedildi.")
        
        # --- AŞAMA 18: LSTM İÇİN 3D TENSÖR (Numpy) EXPORT ---
        print("\n[AI Pipeline] Derin Öğrenme Modeli (LSTM) için 3 Boyutlu Tensörler oluşturuluyor...")
        
        preprocessor = AIPreprocessor(window_size=60)
        # 5M verisini normalize et (Feature Engineering)
        df_5m_ai = preprocessor.preprocess_features(df_5m)
        
        # Tensörleri ve Etiketleri oluştur
        X, y = preprocessor.create_tensors(df_5m_ai, rapor['all_trades'])
        
        if len(X) > 0:
            x_path = os.path.join("data", "X_tensor.npy")
            y_path = os.path.join("data", "y_labels.npy")
            np.save(x_path, X)
            np.save(y_path, y)
            print(f"✅ Başarılı! Tensörler kaydedildi. X: {x_path}, y: {y_path}")
        else:
            print("⚠️ Tensör üretilecek yeterli işlem veya geçmiş veri bulunamadı.")

if __name__ == "__main__":
    import numpy as np
    main()
