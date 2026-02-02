import FinanceDataReader as fdr
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

class ThemeImpactAnalyzer:
    def __init__(self):
        # Fallback: Legacy theme proxies (used if dynamic sector analysis fails)
        self.fallback_themes = {
            "AI/Semi": {"ticker": "000660", "name": "SK하이닉스"},
            "Battery": {"ticker": "373220", "name": "LG에너지솔루션"},
            "Defense": {"ticker": "012450", "name": "한화에어로스페이스"},
            "Nuclear": {"ticker": "034020", "name": "두산에너빌리티"},
            "Bio": {"ticker": "207940", "name": "삼성바이오로직스"},
            "Auto": {"ticker": "005380", "name": "현대자동차"},
            "K-Beauty": {"ticker": "090430", "name": "아모레퍼시픽"},
            "Finance": {"ticker": "105560", "name": "KB금융"},
            "Platform": {"ticker": "035420", "name": "NAVER"}
        }
        self._krx_cache = None
        self._cache_time = None

    def _get_krx_listing(self):
        """Cache KRX listing for 1 hour to avoid repeated API calls"""
        if self._krx_cache is None or \
           (self._cache_time and datetime.now() - self._cache_time > timedelta(hours=1)):
            try:
                self._krx_cache = fdr.StockListing('KRX')
                self._cache_time = datetime.now()
                print(f"[ThemeAnalyzer] Loaded {len(self._krx_cache)} stocks from KRX.")
            except Exception as e:
                print(f"[ThemeAnalyzer] Failed to load KRX listing: {e}")
                self._krx_cache = pd.DataFrame()
        return self._krx_cache

    def _find_sector_peers(self, target_ticker: str, max_peers: int = 6):
        """
        Find peers using a combination of:
        1. Market cap tier (e.g., large cap stocks compared with large cap)
        2. Name clustering (e.g., "현대" stocks, "삼성" stocks)
        Returns list of {ticker, name, marcap}
        """
        krx_df = self._get_krx_listing()
        if krx_df.empty:
            return []

        # Find target stock info
        target_row = krx_df[krx_df['Code'] == target_ticker]
        if target_row.empty:
            print(f"[ThemeAnalyzer] Target {target_ticker} not found in KRX listing.")
            return []

        target_name = target_row.iloc[0]['Name']
        target_marcap = target_row.iloc[0]['Marcap']
        
        # Extract company "family" from name (e.g., "삼성", "현대", "LG")
        # Common Korean company prefixes
        families = ['삼성', 'LG', 'SK', '현대', 'HD현대', '한화', '롯데', 'KT', 'GS', '포스코']
        target_family = None
        for family in families:
            if target_name.startswith(family):
                target_family = family
                break
        
        # Define market cap tiers for comparison
        if target_marcap > 10_000_000_000_000:  # > 10조
            tier = 'mega'
            tier_min = 5_000_000_000_000
            tier_max = float('inf')
        elif target_marcap > 1_000_000_000_000:  # 1~10조
            tier = 'large'
            tier_min = 500_000_000_000
            tier_max = 20_000_000_000_000
        elif target_marcap > 300_000_000_000:  # 0.3~1조
            tier = 'mid'
            tier_min = 100_000_000_000
            tier_max = 2_000_000_000_000
        else:  # < 0.3조
            tier = 'small'
            tier_min = 0
            tier_max = 500_000_000_000
        
        # Filter candidates
        candidates = krx_df[
            (krx_df['Code'] != target_ticker) &
            (krx_df['Marcap'] >= tier_min) &
            (krx_df['Marcap'] <= tier_max)
        ].copy()
        
        # Prioritize same family stocks
        if target_family:
            family_peers = candidates[candidates['Name'].str.startswith(target_family)]
            if len(family_peers) > 0:
                family_peers = family_peers.sort_values('Marcap', ascending=False).head(max_peers)
                peers = []
                for _, row in family_peers.iterrows():
                    peers.append({
                        'ticker': row['Code'],
                        'name': row['Name'],
                        'marcap': row['Marcap'],
                        'match_type': 'family'
                    })
                if len(peers) >= 3:  # If we have enough family peers, use them
                    return peers[:max_peers]
        
        # Otherwise, use top market cap peers from the same tier
        candidates = candidates.sort_values('Marcap', ascending=False).head(max_peers * 2)
        
        peers = []
        for _, row in candidates.iterrows():
            peers.append({
                'ticker': row['Code'],
                'name': row['Name'],
                'marcap': row['Marcap'],
                'match_type': 'tier'
            })
            if len(peers) >= max_peers:
                break
        
        return peers

    def analyze_themes(self, target_ticker: str):
        """
        Dynamic sector-based theme analysis:
        1. Identify target's sector
        2. Find top market cap peers in that sector
        3. Calculate correlation with each peer
        4. Fallback to legacy themes if sector analysis fails
        """
        try:
            # Setup: Time range for correlation analysis
            end = datetime.now()
            start = end - timedelta(days=90)
            s_date = start.strftime('%Y-%m-%d')
            e_date = end.strftime('%Y-%m-%d')
            
            # Fetch target stock price data
            target_data = fdr.DataReader(target_ticker, s_date, e_date)['Close']
            if target_data.empty or len(target_data) < 30:
                return {"error": "Insufficient Data"}
            
            target_data.name = "Target"

            # === DYNAMIC SECTOR ANALYSIS ===
            peers = self._find_sector_peers(target_ticker, max_peers=6)
            
            if peers:
                print(f"[ThemeAnalyzer] Found {len(peers)} sector peers for {target_ticker}.")
                results = []
                
                # Determine display label based on match type
                krx_df = self._get_krx_listing()
                target_row = krx_df[krx_df['Code'] == target_ticker]
                target_name = target_row.iloc[0]['Name'] if not target_row.empty else ''
                
                # Extract family for display
                families = ['삼성', 'LG', 'SK', '현대', 'HD현대', '한화', '롯데', 'KT', 'GS', '포스코']
                display_label = None
                for family in families:
                    if target_name.startswith(family):
                        display_label = f"{family} 계열사"
                        break
                
                if not display_label:
                    # Use tier-based label
                    if peers[0].get('match_type') == 'tier':
                        display_label = "동일 시가총액 대형주"
                    else:
                        display_label = "유사 종목군"
                
                for peer in peers:
                    try:
                        peer_data = fdr.DataReader(peer['ticker'], s_date, e_date)['Close']
                        peer_data.name = "Peer"
                        
                        # Merge and calculate correlation
                        df = pd.concat([target_data, peer_data], axis=1).dropna()
                        if len(df) < 30:
                            continue
                        
                        corr = float(np.nan_to_num(df["Target"].corr(df["Peer"])))
                        
                        # Keep moderate+ correlations
                        if corr > 0.3:
                            results.append({
                                "theme": display_label,
                                "correlation": round(corr, 2),
                                "leader_name": peer['name'],
                                "leader_ticker": peer['ticker'],
                                "is_leader": False,
                                "marcap": peer['marcap']
                            })
                    except Exception as e:
                        print(f"[ThemeAnalyzer] Failed to analyze {peer['ticker']}: {e}")
                        continue
                
                # Sort by correlation
                results.sort(key=lambda x: x['correlation'], reverse=True)
                
                if results:
                    top_themes = results[:3]
                    primary = top_themes[0]
                    
                    msg = f"이 종목은 '{display_label}' 그룹에 속하며, "\
                          f"동종 업계 대표주인 {primary['leader_name']}와 {int(primary['correlation']*100)}% 동행성을 보입니다."
                    
                    return {
                        "summary": display_label,
                        "top_themes": top_themes,
                        "message": msg,
                        "analysis_type": "dynamic_sector"
                    }
            
            # === FALLBACK: LEGACY THEME ANALYSIS ===
            print(f"[ThemeAnalyzer] Dynamic sector analysis unavailable. Using legacy themes.")
            results = []
            
            for theme_key, proxy in self.fallback_themes.items():
                if target_ticker == proxy['ticker']:
                    results.append({
                        "theme": theme_key,
                        "correlation": 1.0,
                        "leader_name": proxy['name'],
                        "is_leader": True
                    })
                    continue

                try:
                    leader = fdr.DataReader(proxy['ticker'], s_date, e_date)['Close']
                    leader.name = "Leader"
                    
                    df = pd.concat([target_data, leader], axis=1).dropna()
                    if len(df) < 30:
                        continue
                    
                    corr = float(np.nan_to_num(df["Target"].corr(df["Leader"])))
                    
                    if corr > 0.4:
                        results.append({
                            "theme": theme_key,
                            "correlation": round(corr, 2),
                            "leader_name": proxy['name'],
                            "is_leader": False
                        })
                except:
                    continue
            
            results.sort(key=lambda x: x['correlation'], reverse=True)
            top_themes = results[:3]
            
            if not top_themes:
                return {
                    "summary": "Independent",
                    "top_themes": [],
                    "message": "뚜렷한 테마성 없이 독자적 움직임을 보이고 있습니다.",
                    "analysis_type": "legacy_fallback"
                }
            
            primary_theme = top_themes[0]
            if primary_theme['is_leader']:
                msg = f"이 종목은 [{primary_theme['theme']}] 테마의 대장주입니다."
            else:
                msg = f"이 종목은 [{primary_theme['theme']}] 테마와 가장 강하게 연동됩니다. ({primary_theme['leader_name']}와 동행)"

            return {
                "summary": primary_theme['theme'],
                "top_themes": top_themes,
                "message": msg,
                "analysis_type": "legacy_fallback"
            }

        except Exception as e:
            print(f"[ThemeAnalyzer] Critical Error: {e}")
            import traceback
            traceback.print_exc()
            return {"error": str(e)}
