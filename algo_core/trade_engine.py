import pandas as pd
from algo_core.structure_engine import MarketState

class TradeEngine:
    def __init__(self):
        self.pending_orders = []
        self.active_trades = []
        self.trade_history = []
        
    def run_simulation(self, df):
        """
        RL Veri Madenciliği (Data Mining) Modu: 
        Katı filtreler (Kilitler) kaldırıldı. Önüne gelen her OB'ye limit emir atılır.
        Amaç: Yapay zeka modelinin tüm piyasa bağlamını (State) işlem sonucu (Reward) ile birlikte görebilmesidir.
        """
        
        for idx, row in df.iterrows():
            event = row['Event']
            high = row['High']
            low = row['Low']
            htf_state = row['HTF_State']
            
            # 1. EMİR İPTALİ KALDIRILDI!
            # (Yapay zekanın terste kalan işlemleri de görmesi ve sonuçlarını öğrenmesi gerekiyor)

            # 2. PUSU KURMA (Filtresiz Her Fırsata Giriş)
            if event in ["BOS_UP", "CHoCH_UP"]:
                if pd.notna(row['OB_High']) and pd.notna(row['Strong_Low']):
                    entry = row['OB_High']
                    sl = row['Strong_Low']
                    risk = entry - sl
                    
                    if risk > 0:
                        tp = entry + (3 * risk) # 1:3 R/R
                        self.pending_orders.append({
                            'id': len(self.trade_history) + len(self.pending_orders) + len(self.active_trades) + 1,
                            'type': 'LONG',
                            'entry_price': entry,
                            'sl': sl,
                            'tp': tp,
                            'status': 'PENDING',
                            'open_time': idx,
                            # RL İÇİN DURUM (STATE) ÖZELLİKLERİ
                            'state_1h_pd': row.get('HTF_1H_PD', '-'),
                            'state_15m_trend': "BULLISH" if htf_state == MarketState.BULLISH else "BEARISH",
                            'state_5m_event': event,
                            'fvg_size': row.get('FVG_Size', 0.0),
                            'risk_pips': risk
                        })
                        
            elif event in ["BOS_DOWN", "CHoCH_DOWN"]:
                if pd.notna(row['OB_Low']) and pd.notna(row['Strong_High']):
                    entry = row['OB_Low']
                    sl = row['Strong_High']
                    risk = sl - entry
                    
                    if risk > 0:
                        tp = entry - (3 * risk) # 1:3 R/R
                        self.pending_orders.append({
                            'id': len(self.trade_history) + len(self.pending_orders) + len(self.active_trades) + 1,
                            'type': 'SHORT',
                            'entry_price': entry,
                            'sl': sl,
                            'tp': tp,
                            'status': 'PENDING',
                            'open_time': idx,
                            # RL İÇİN DURUM (STATE) ÖZELLİKLERİ
                            'state_1h_pd': row.get('HTF_1H_PD', '-'),
                            'state_15m_trend': "BULLISH" if htf_state == MarketState.BULLISH else "BEARISH",
                            'state_5m_event': event,
                            'fvg_size': row.get('FVG_Size', 0.0),
                            'risk_pips': risk
                        })

            # 3. TETİĞE BASMA (Mitigation - İşleme Giriş)
            still_pending = []
            for order in self.pending_orders:
                triggered = False
                if order['type'] == 'LONG' and low <= order['entry_price']:
                    order['status'] = 'ACTIVE'
                    order['mitigation_time'] = idx
                    self.active_trades.append(order)
                    triggered = True
                elif order['type'] == 'SHORT' and high >= order['entry_price']:
                    order['status'] = 'ACTIVE'
                    order['mitigation_time'] = idx
                    self.active_trades.append(order)
                    triggered = True
                
                if not triggered:
                    still_pending.append(order)
            self.pending_orders = still_pending
            
            # 4. AKTİF İŞLEMLERİN SONUÇLANMASI (TP / SL)
            still_active = []
            for trade in self.active_trades:
                closed = False
                
                if trade['type'] == 'LONG':
                    if low <= trade['sl']:
                        trade['status'] = 'LOSS'
                        trade['close_time'] = idx
                        trade['pnl'] = -1
                        self.trade_history.append(trade)
                        closed = True
                    elif high >= trade['tp']:
                        trade['status'] = 'WIN'
                        trade['close_time'] = idx
                        trade['pnl'] = 3
                        self.trade_history.append(trade)
                        closed = True
                        
                elif trade['type'] == 'SHORT':
                    if high >= trade['sl']:
                        trade['status'] = 'LOSS'
                        trade['close_time'] = idx
                        trade['pnl'] = -1
                        self.trade_history.append(trade)
                        closed = True
                    elif low <= trade['tp']:
                        trade['status'] = 'WIN'
                        trade['close_time'] = idx
                        trade['pnl'] = 3
                        self.trade_history.append(trade)
                        closed = True
                        
                if not closed:
                    still_active.append(trade)
            self.active_trades = still_active

        return self._generate_report()

    def _generate_report(self):
        closed_trades = [t for t in self.trade_history if t['status'] in ['WIN', 'LOSS']]
        total_trades = len(closed_trades)
        wins = len([t for t in closed_trades if t['status'] == 'WIN'])
        losses = len([t for t in closed_trades if t['status'] == 'LOSS'])
        
        win_rate = (wins / total_trades * 100) if total_trades > 0 else 0
        total_pnl = sum(t.get('pnl', 0) for t in closed_trades)
        
        report = {
            'total_trades': total_trades,
            'wins': wins,
            'losses': losses,
            'win_rate': win_rate,
            'total_r': total_pnl,
            'all_trades': closed_trades
        }
        return report
