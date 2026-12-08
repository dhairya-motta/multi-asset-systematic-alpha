//+------------------------------------------------------------------+
//|                               ConfigE_10Engine_Master_EA.mq5     |
//|   12-Engine Multi-Asset Trend, MR, Crypto & NQ M5 Noise-ER20     |
//| XAU(D1+H1+H1MR) | USTEC(M15+H4MR+M5ER20) | DE40 | US500 | JP225 | EUR | BTC(C1+C2) |
//+------------------------------------------------------------------+
#property copyright "Dhairya Motta — Config E 12-Engine (11E + N1 M5 Noise-ER20 Gap) Portfolio"
#property version   "4.40"
#property strict

#include <Trade\Trade.mqh>
#include <Trade\PositionInfo.mqh>
#include <Trade\OrderInfo.mqh>

enum ENUM_PORTFOLIO_MODE
{
   MODE_PERSONAL_1X      = 0,  // Personal 1.0x Base (Compounding | 0.35% GM / 0.15% EMAs & MR)
   MODE_PERSONAL_15X     = 1,  // Personal 1.5x Mild (Compounding | 0.525% GM / 0.225% EMAs & MR)
   MODE_PROP_V2B_P1      = 2,  // FundedNext V2b Phase 1 (2.25x Fixed | 0.788% GM / 0.338% Others)
   MODE_PROP_V2B_P2      = 3,  // FundedNext V2b Phase 2 (2.00x Fixed | 0.700% GM / 0.300% Others)
   MODE_PROP_V2B_FUNDED  = 4,  // FundedNext V2b Funded (1.50x Fixed | 0.525% GM / 0.225% Others)
   MODE_5ERS_SWEET_P1    = 5,  // The5ers HS Sweet P1 (2.00x Fixed | 0.700% GM / 0.300% Others)
   MODE_5ERS_SWEET_P2    = 6,  // The5ers HS Sweet P2 (1.50x Fixed | 0.525% GM / 0.225% Others)
   MODE_5ERS_SWEET_FD    = 7,  // The5ers HS Sweet Funded (1.25x Fixed | 0.438% GM / 0.188% Others)
   MODE_5ERS_SAFE_P1     = 8,  // The5ers HS Safe P1 (1.50x Fixed | 0.525% GM / 0.225% Others)
   MODE_5ERS_SAFE_P2     = 9,  // The5ers HS Safe P2 (1.25x Fixed | 0.438% GM / 0.188% Others)
   MODE_5ERS_SAFE_FD     = 10, // The5ers HS Safe Funded (1.00x Fixed | 0.350% GM / 0.150% Others)
   MODE_CUSTOM           = 11  // Custom Multiplier & Capital Mode
};

enum ENUM_PROP_HEDGE_RULE
{
   PROP_RULE_NONE = 0, // Off (Personal / Unfiltered)
   PROP_RULE_A    = 1, // Rule A: No Same-Symbol Hedge Only
   PROP_RULE_B    = 2, // Rule B: No Same-Symbol OR Cross-Index Hedge (The5ers Recommended)
   PROP_RULE_C    = 3  // Rule C: Rule B + Cap Max Indices Same Direction
};

enum ENUM_REGIME_MODE
{
   REGIME_BASELINE_9E    = 0, // Choice 1: Baseline 9E (No D1 SMA50 Regime Filter)
   REGIME_R6_SMA50_TILT  = 1, // Choice 2: R6 Tilt (1.20x D1 SMA50 Aligned / 0.65x Counter) ★ Recommended
   REGIME_R5_PROP_SHIELD = 2  // Choice 3: R5 Prop-Shield (Binary Trend @ D1 SMA50 + MR All)
};

input group "=== PORTFOLIO RISK SETTINGS ==="
input ENUM_PORTFOLIO_MODE InpMode             = MODE_5ERS_SWEET_P1; // Portfolio Risk Preset
input double              InpCustomMult       = 1.00;               // Custom Risk Multiplier (MODE_CUSTOM only)
input bool                InpCustomFixedCap   = true;               // Use Fixed Reference Capital? (MODE_CUSTOM only)
input double              InpPropRefCapital   = 100000.0;           // Prop Reference Capital (Account Ccy)
input bool                InpUseDailyLossGuard= true;               // Enable Daily Loss Guard (Prop Safety)
input double              InpDailyMaxLossUsd  = 3600.0;             // Max Daily Floating Drop Before Flatten ($, 4% Limit=$4k)
input bool                InpDrawDashboard    = true;               // Show Live Chart Status Comment

input group "=== PROP COMPLIANCE & SAFETY GUARDS (THE5ERS HIGH STAKES) ==="
input ENUM_PROP_HEDGE_RULE InpPropRuleMode        = PROP_RULE_B; // Anti-Hedge Compliance Filter
input int                  InpMaxSameDirIndices   = 2;           // Max Equity Indices Same Direction (Rule C only)
input bool                 InpUseNewsGuard        = true;        // Block Entries Near High-Impact News (+/- Buffer)
input int                  InpNewsBufferMin       = 5;           // News Blackout Window Each Side (Minutes, >=2)
input bool                 InpCancelPendingInNews = true;        // Delete E1 Limit Order During Red-Folder News
input bool                 InpCheckFreeMargin     = true;        // Pre-Check OrderCalcMargin Before Entry
input double               InpMaxSpreadRiskFrac   = 0.25;        // Max Spread Fraction of Stop Distance (Rollover Guard)

input group "=== D1 SMA(50) REGIME OVERLAY (CHOICES 1, 2 & 3) ==="
input ENUM_REGIME_MODE InpRegimeMode        = REGIME_R6_SMA50_TILT; // Regime Mode (Baseline / R6 Tilt / R5 Shield)
input int              InpRegimeSmaLen      = 50;                   // Completed Daily Close SMA Period (D-1)
input double           InpSma50AlignedMult  = 1.20;                 // Choice 2: Trend Risk Mult When Aligned w/ D1 SMA(50)
input double           InpSma50CounterMult  = 0.65;                 // Choice 2: Trend Risk Mult When Counter D1 SMA(50)

input group "=== BROKER SYMBOL NAMES (Auto-Aliases Supported) ==="
input string InpSymGold = "XAUUSD"; // Gold Symbol (XAUUSD)
input string InpSymNQ   = "USTEC";  // Nasdaq 100 Symbol (USTEC / NAS100)
input string InpSymDAX  = "DE40";   // Germany 40 Symbol (DE40 / GER40)
input string InpSymSPX  = "US500";  // S&P 500 Symbol (US500 / SPX500)
input string InpSymJPX  = "JP225";  // Nikkei 225 Symbol (JP225 / JPN225 / NI225)
input string InpSymEUR  = "EURUSD"; // EUR/USD Symbol (EURUSD)
input string InpSymBTC  = "BTCUSD"; // Bitcoin Symbol (BTCUSD / BTCUSDT / BITCOIN)

input group "=== ENGINE TOGGLES & MAGIC NUMBERS ==="
input bool InpEnable_GM     = true;  // Enable E1: Gold Daily Manipulation (D1/72h)
input bool InpEnable_NQ     = true;  // Enable E2: NQ 15m EMA 60/180 10RR LongOnly
input bool InpEnable_G1H    = true;  // Enable E3: Gold 1H EMA 5/35 4RR LongOnly
input bool InpEnable_DAX    = true;  // Enable E4: DAX 15m EMA 25/40 8RR BothDirs
input bool InpEnable_SPX    = true;  // Enable E5: SPX 4h EMA 25/50 6RR LongOnly
input bool InpEnable_JPX    = true;  // Enable E6: JPX 30m EMA 5/15 10RR LongOnly
input bool InpEnable_EUR    = true;  // Enable E7: EURUSD 1h EMA 30/50 4RR BothDirs
input bool InpEnable_NQ_MR  = true;  // Enable E8: NQ 4h BB(25,2.5)+ADX<25 3RR BothDirs
input bool InpEnable_XAU_MR = true;  // Enable E9: Gold 1H BB(30,1.75)+SMA200 Snap 3RR BothDirs
input bool InpEnable_SPX_MR = false; // Enable E10: SPX 4H BB(30,2.50) (Disabled in 9E: -86% swap drag)
input bool InpEnable_BTC_C1 = true;  // Enable C1: BTC 1H Keltner(20,3.0) BOTH 6RR
input bool InpEnable_BTC_C2 = true;  // Enable C2: BTC 4H Keltner(15,3.0) LONG 3RR
input bool InpEnable_NQ_ER  = true;  // Enable N1: NQ M5 Noise-ER20 + Cash Gap (0.25% Flat)

input group "=== N1 (NQ M5 NOISE-ER20 GAP) CLOCK & SIZING ==="
input double InpNqErRiskPct     = 0.25; // N1 Base Risk % @ 1.0x (Default 0.25%)
input int    InpBrokerUtcWinter = 2;    // Broker Winter UTC Offset (ICMarkets/5ers EET = +2)
input int    InpBrokerDstRule   = 1;    // Broker DST Rule (0=None, 1=US DST [ICMarkets], 2=EU/EET DST)

#define MAGIC_GM      61001
#define MAGIC_NQ      61002
#define MAGIC_G1H     61003
#define MAGIC_DAX     61004
#define MAGIC_SPX     61005
#define MAGIC_JPX     61006
#define MAGIC_EUR     61007
#define MAGIC_NQ_MR   61008
#define MAGIC_XAU_MR  61009
#define MAGIC_SPX_MR  61010
#define MAGIC_BTC_C1  61011
#define MAGIC_BTC_C2  61012
#define MAGIC_NQ_ER   61013

CTrade        g_trade;
CPositionInfo g_pos;
COrderInfo    g_ord;

// Resolved broker symbols
string g_symGold = "";
string g_symNQ   = "";
string g_symDAX  = "";
string g_symSPX  = "";
string g_symJPX  = "";
string g_symEUR  = "";
string g_symBTC  = "";

// Indicator handles
int g_hGM_Ema20    = INVALID_HANDLE, g_hGM_Ema50    = INVALID_HANDLE;
int g_hNQ_EmaF     = INVALID_HANDLE, g_hNQ_EmaS     = INVALID_HANDLE, g_hNQ_Atr    = INVALID_HANDLE;
int g_hG1H_EmaF    = INVALID_HANDLE, g_hG1H_EmaS    = INVALID_HANDLE;
int g_hDAX_EmaF    = INVALID_HANDLE, g_hDAX_EmaS    = INVALID_HANDLE, g_hDAX_Atr   = INVALID_HANDLE;
int g_hSPX_EmaF    = INVALID_HANDLE, g_hSPX_EmaS    = INVALID_HANDLE, g_hSPX_Atr   = INVALID_HANDLE;
int g_hJPX_EmaF    = INVALID_HANDLE, g_hJPX_EmaS    = INVALID_HANDLE, g_hJPX_Atr   = INVALID_HANDLE;
int g_hEUR_EmaF    = INVALID_HANDLE, g_hEUR_EmaS    = INVALID_HANDLE, g_hEUR_Atr   = INVALID_HANDLE;
int g_hNQMR_Bands  = INVALID_HANDLE, g_hNQMR_Adx    = INVALID_HANDLE, g_hNQMR_Atr  = INVALID_HANDLE;
int g_hXAUMR_Bands = INVALID_HANDLE, g_hXAUMR_Sma200= INVALID_HANDLE, g_hXAUMR_Atr = INVALID_HANDLE;
int g_hSPXMR_Bands = INVALID_HANDLE, g_hSPXMR_Atr   = INVALID_HANDLE;
int g_hBTC1_Ema20  = INVALID_HANDLE, g_hBTC1_Atr14  = INVALID_HANDLE;
int g_hBTC2_Ema15  = INVALID_HANDLE, g_hBTC2_Atr14  = INVALID_HANDLE;
int g_hNQER_Ema16  = INVALID_HANDLE;

// Last processed bar timestamps
datetime g_lastBar_GM     = 0;
datetime g_lastBar_NQ     = 0;
datetime g_lastBar_G1H    = 0;
datetime g_lastBar_DAX    = 0;
datetime g_lastBar_SPX    = 0;
datetime g_lastBar_JPX    = 0;
datetime g_lastBar_EUR    = 0;
datetime g_lastBar_NQ_MR  = 0;
datetime g_lastBar_XAU_MR = 0;
datetime g_lastBar_SPX_MR = 0;
datetime g_lastBar_BTC_C1 = 0;
datetime g_lastBar_BTC_C2 = 0;
datetime g_lastBar_NQ_ER  = 0;

// N1 (NQ M5 Noise-ER20 Gap) daily state & 14-session noise cache
int      g_nqer_ymd         = -1;
bool     g_nqer_armed       = true;
double   g_nqer_extreme     = 0.0;
int      g_nqer_cache_ymd   = -1;
double   g_nqer_todayOp0930 = 0.0;
double   g_nqer_prevCl1600  = 0.0;
double   g_nqer_mNoise[289];

// Daily floating drawdown tracker (persisted via GlobalVariables)
int      g_guardDayYMD     = -1;
double   g_dayStartEquity  = 0.0;
bool     g_haltedToday     = false;
bool     g_newsOfflineWarn = false;

string GetGvPrefix()
{
   return StringFormat("CE10_%I64d_", AccountInfoInteger(ACCOUNT_LOGIN));
}

bool IsEquityIndexSym(const string sym)
{
   if(sym == "") return false;
   return (sym == g_symNQ || sym == g_symDAX || sym == g_symSPX || sym == g_symJPX);
}

bool IsMarketSessionOpen(const string sym)
{
   if(sym == "") return false;
   if(SymbolInfoInteger(sym, SYMBOL_TRADE_MODE) != SYMBOL_TRADE_MODE_FULL) return false;
   datetime now = TimeCurrent();
   MqlDateTime dt;
   TimeToStruct(now, dt);
   int secNow = dt.hour * 3600 + dt.min * 60 + dt.sec;
   datetime fT = 0, tT = 0;
   for(int s = 0; s < 8; s++)
   {
      if(!SymbolInfoSessionTrade(sym, (ENUM_DAY_OF_WEEK)dt.day_of_week, s, fT, tT))
         break;
      int fSec = (int)(fT % 86400);
      int tSec = (tT >= 86400) ? 86400 : (int)(tT % 86400);
      if(tSec == 0) tSec = 86400;
      if(secNow >= fSec && secNow < tSec)
         return true;
   }
   return false;
}

bool IsPortfolioMagic(long magic)
{
   return (magic >= MAGIC_GM && magic <= MAGIC_NQ_ER);
}

bool IsAntiHedgeBlocked(const string sym, ENUM_ORDER_TYPE otype, string &reason)
{
   reason = "";
   if(InpPropRuleMode == PROP_RULE_NONE) return false;

   bool wantLong = (otype == ORDER_TYPE_BUY || otype == ORDER_TYPE_BUY_LIMIT || otype == ORDER_TYPE_BUY_STOP);
   bool isIdx    = IsEquityIndexSym(sym);

   string activeIdxSyms[16];
   int sameDirDistinct = 0;

   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      if(!g_pos.SelectByIndex(i)) continue;
      long mg = g_pos.Magic();
      if(!IsPortfolioMagic(mg)) continue;

      string pSym   = g_pos.Symbol();
      bool   pLong  = (g_pos.PositionType() == POSITION_TYPE_BUY);

      if(pSym == sym && pLong != wantLong)
      {
         reason = StringFormat("Rule%s SameSym opposite pos open on %s", (InpPropRuleMode==PROP_RULE_A?"A":(InpPropRuleMode==PROP_RULE_B?"B":"C")), sym);
         return true;
      }

      if((InpPropRuleMode == PROP_RULE_B || InpPropRuleMode == PROP_RULE_C) && isIdx && IsEquityIndexSym(pSym))
      {
         if(pLong != wantLong)
         {
            reason = StringFormat("Rule%s CrossIndex opposite pos open (%s vs %s)", (InpPropRuleMode==PROP_RULE_B?"B":"C"), sym, pSym);
            return true;
         }
         if(InpPropRuleMode == PROP_RULE_C && pSym != sym)
         {
            bool seen = false;
            for(int k = 0; k < sameDirDistinct; k++)
               if(activeIdxSyms[k] == pSym) { seen = true; break; }
            if(!seen && sameDirDistinct < 16)
               activeIdxSyms[sameDirDistinct++] = pSym;
         }
      }
   }

   if(InpPropRuleMode == PROP_RULE_C && isIdx && sameDirDistinct >= InpMaxSameDirIndices)
   {
      reason = StringFormat("RuleC MaxSameDirIndices=%d already open on %s side", InpMaxSameDirIndices, (wantLong ? "LONG" : "SHORT"));
      return true;
   }
   return false;
}

bool IsHighImpactNewsWindow(string &evTitle)
{
   evTitle = "";
   if(!InpUseNewsGuard || MQLInfoInteger(MQL_TESTER)) return false;

   datetime nowSrv = TimeTradeServer();
   if(nowSrv <= 0) nowSrv = TimeCurrent();
   int bufSec = MathMax(InpNewsBufferMin, 2) * 60;
   datetime tFrom = nowSrv - bufSec;
   datetime tTo   = nowSrv + bufSec;

   MqlCalendarValue vals[];
   ArrayResize(vals, 0);
   ResetLastError();
   int cnt = CalendarValueHistory(vals, tFrom, tTo);
   if(cnt < 0)
   {
      int err = GetLastError();
      if(!g_newsOfflineWarn)
      {
         PrintFormat("[NEWS GUARD] CalendarValueHistory unavailable (err=%d) — continuing safely.", err);
         g_newsOfflineWarn = true;
      }
      return false;
   }

   for(int i = 0; i < cnt; i++)
   {
      MqlCalendarEvent ev;
      MqlCalendarCountry ctry;
      if(!CalendarEventById(vals[i].event_id, ev)) continue;
      if(ev.importance != CALENDAR_IMPORTANCE_HIGH) continue;
      if(!CalendarCountryById(ev.country_id, ctry)) continue;
      if(ctry.currency == "USD" || ctry.currency == "EUR" || ctry.currency == "JPY")
      {
         evTitle = StringFormat("%s %s", ctry.currency, ev.name);
         return true;
      }
   }
   return false;
}

//+------------------------------------------------------------------+
//| Helper: Resolve Broker Symbol With Fallback Aliases               |
//+------------------------------------------------------------------+
string ResolveSymbol(const string primary, const string a1, const string a2, const string a3, const string a4)
{
   string candidates[5];
   candidates[0] = primary;
   candidates[1] = a1;
   candidates[2] = a2;
   candidates[3] = a3;
   candidates[4] = a4;
   for(int i = 0; i < 5; i++)
   {
      if(candidates[i] == "") continue;
      if(SymbolSelect(candidates[i], true))
         return candidates[i];
      int total = SymbolsTotal(false);
      for(int s = 0; s < total; s++)
      {
         string nm = SymbolName(s, false);
         if(StringFind(nm, candidates[i]) == 0 && SymbolSelect(nm, true))
            return nm;
      }
   }
   return "";
}

//+------------------------------------------------------------------+
//| Helper: Get Active Risk Multiplier & Reference Capital           |
//+------------------------------------------------------------------+
double GetActiveMultiplier()
{
   switch(InpMode)
   {
      case MODE_PERSONAL_1X:     return 1.00;
      case MODE_PERSONAL_15X:    return 1.50;
      case MODE_PROP_V2B_P1:     return 2.25;
      case MODE_PROP_V2B_P2:     return 2.00;
      case MODE_PROP_V2B_FUNDED: return 1.50;
      case MODE_5ERS_SWEET_P1:   return 2.00;
      case MODE_5ERS_SWEET_P2:   return 1.50;
      case MODE_5ERS_SWEET_FD:   return 1.25;
      case MODE_5ERS_SAFE_P1:    return 1.50;
      case MODE_5ERS_SAFE_P2:    return 1.25;
      case MODE_5ERS_SAFE_FD:    return 1.00;
      default:                   return InpCustomMult;
   }
}

bool IsFixedCapitalMode()
{
   if(InpMode == MODE_PERSONAL_1X || InpMode == MODE_PERSONAL_15X) return false;
   if(InpMode == MODE_CUSTOM) return InpCustomFixedCap;
   return true;
}

double GetRiskDollars(double baseWeight)
{
   double cap = IsFixedCapitalMode() ? InpPropRefCapital : AccountInfoDouble(ACCOUNT_BALANCE);
   return cap * baseWeight * GetActiveMultiplier();
}

bool IsMeanReversionMagic(long magic)
{
   return (magic == MAGIC_NQ_MR || magic == MAGIC_XAU_MR || magic == MAGIC_SPX_MR);
}

bool IsFlatWeightMagic(long magic)
{
   return (IsMeanReversionMagic(magic) || magic == MAGIC_BTC_C1 || magic == MAGIC_BTC_C2 || magic == MAGIC_NQ_ER);
}

// Strict zero-lookahead D-1 close vs D1 SMA(50) regime multiplier for Trend/Breakout (E1-E7)
// MR engines (E8-E10) and Crypto Keltner engines (C1-C2) always retain 1.00x; returns 0.00 to block counter-trend entries in REGIME_R5_PROP_SHIELD.
double GetRegimeRiskMult(const string sym, ENUM_ORDER_TYPE otype, long magic)
{
   if(InpRegimeMode == REGIME_BASELINE_9E || IsFlatWeightMagic(magic))
      return 1.00;
   if(sym == "" || InpRegimeSmaLen <= 1)
      return 1.00;

   double sum = 0.0;
   double cl1 = iClose(sym, PERIOD_D1, 1);
   if(cl1 <= 0.0) return 1.00;
   for(int k = 1; k <= InpRegimeSmaLen; k++)
   {
      double ck = iClose(sym, PERIOD_D1, k);
      if(ck <= 0.0) return 1.00;
      sum += ck;
   }
   double sma = sum / (double)InpRegimeSmaLen;
   bool aligned = (otype == ORDER_TYPE_BUY || otype == ORDER_TYPE_BUY_LIMIT) ? (cl1 > sma) : (cl1 < sma);

   if(InpRegimeMode == REGIME_R6_SMA50_TILT)
      return aligned ? InpSma50AlignedMult : InpSma50CounterMult;
   if(InpRegimeMode == REGIME_R5_PROP_SHIELD)
      return aligned ? 1.00 : 0.00;
   return 1.00;
}

//+------------------------------------------------------------------+
//| Helper: Exact Multi-Currency Risk-Based Lot Sizing               |
//+------------------------------------------------------------------+
double CalcLotsByRisk(const string sym, ENUM_ORDER_TYPE otype, double entryPrice, double slPrice, double riskUsd)
{
   if(sym == "" || riskUsd <= 0.0 || MathAbs(entryPrice - slPrice) <= 0.0)
      return 0.0;

   double pnlPerLot = 0.0;
   bool ok = OrderCalcProfit(otype, sym, 1.0, entryPrice, slPrice, pnlPerLot);
   if(!ok || pnlPerLot >= 0.0)
   {
      double tv = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_VALUE_LOSS);
      if(tv <= 0.0) tv = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_VALUE);
      double ts = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_SIZE);
      if(tv <= 0.0 || ts <= 0.0) return 0.0;
      pnlPerLot = -(MathAbs(entryPrice - slPrice) / ts) * tv;
   }

   double lossPerLot = MathAbs(pnlPerLot);
   if(lossPerLot <= 0.0) return 0.0;

   double minVol  = SymbolInfoDouble(sym, SYMBOL_VOLUME_MIN);
   double maxVol  = SymbolInfoDouble(sym, SYMBOL_VOLUME_MAX);
   double stepVol = SymbolInfoDouble(sym, SYMBOL_VOLUME_STEP);
   if(stepVol <= 0.0) stepVol = 0.01;

   double rawLots = riskUsd / lossPerLot;
   double lots = MathFloor(rawLots / stepVol) * stepVol;
   if(lots < minVol)
   {
      if(minVol * lossPerLot <= riskUsd * 1.35)
         lots = minVol;
      else
         return 0.0;
   }
   if(lots > maxVol) lots = maxVol;
   int vdigits = 2;
   if(stepVol >= 1.0) vdigits = 0;
   else if(stepVol >= 0.1) vdigits = 1;
   else if(stepVol >= 0.01) vdigits = 2;
   else vdigits = 3;
   return NormalizeDouble(lots, vdigits);
}

//+------------------------------------------------------------------+
//| Helper: Count Open Positions / Pending Orders for Magic          |
//+------------------------------------------------------------------+
int CountPositions(long magic)
{
   int cnt = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      if(g_pos.SelectByIndex(i) && g_pos.Magic() == magic)
         cnt++;
   }
   return cnt;
}

int CountPendingOrders(long magic)
{
   int cnt = 0;
   for(int i = OrdersTotal() - 1; i >= 0; i--)
   {
      if(g_ord.SelectByIndex(i) && g_ord.Magic() == magic)
         cnt++;
   }
   return cnt;
}

//+------------------------------------------------------------------+
//| Helper: Enforce Max-Hold Time-Stop Using Exact Market Bars       |
//+------------------------------------------------------------------+
void CheckBarMaxHold(const string sym, ENUM_TIMEFRAMES tf, long magic, int maxBars)
{
   if(sym == "" || maxBars <= 0 || !IsMarketSessionOpen(sym)) return;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      if(!g_pos.SelectByIndex(i)) continue;
      if(g_pos.Magic() != magic || g_pos.Symbol() != sym) continue;

      datetime openTime = (datetime)g_pos.Time();
      int barsHeld = iBarShift(sym, tf, openTime, false);
      if(barsHeld >= maxBars)
      {
         g_trade.SetExpertMagicNumber(magic);
         if(!g_trade.PositionClose(g_pos.Ticket()))
            PrintFormat("[TimeExit] Failed closing #%I64u on %s (err %d)", g_pos.Ticket(), sym, GetLastError());
         else
            PrintFormat("[TimeExit] Closed #%I64u on %s after %d bars (%s)", g_pos.Ticket(), sym, barsHeld, EnumToString(tf));
      }
   }
}

//+------------------------------------------------------------------+
//| Helper: Flatten All Portfolio Positions & Pending Orders         |
//+------------------------------------------------------------------+
void EmergencyFlattenAll(const string reason)
{
   PrintFormat("[DAILY GUARD] Triggered (%s). Closing all bot positions & orders!", reason);
   for(int i = OrdersTotal() - 1; i >= 0; i--)
   {
      if(g_ord.SelectByIndex(i))
      {
         long mg = g_ord.Magic();
         if(IsPortfolioMagic(mg))
            g_trade.OrderDelete(g_ord.Ticket());
      }
   }
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      if(g_pos.SelectByIndex(i))
      {
         long mg = g_pos.Magic();
         if(IsPortfolioMagic(mg))
         {
            g_trade.SetExpertMagicNumber(mg);
            g_trade.PositionClose(g_pos.Ticket());
         }
      }
   }
}

//+------------------------------------------------------------------+
//| Helper: Normalize & Place Market Order                           |
//+------------------------------------------------------------------+
// Returns false ONLY when broker rejects with TRADE_RETCODE_MARKET_CLOSED (10018) so bar signal can retry on market open
bool OpenMarketTrade(const string sym, ENUM_ORDER_TYPE otype, double riskDist, double rrTarget, double baseWeight, long magic, const string tag)
{
   double regimeMult = GetRegimeRiskMult(sym, otype, magic);
   if(regimeMult <= 0.0)
   {
      PrintFormat("[%s] Skipped by R5 Prop-Shield (counter D1 SMA%d) on %s.", tag, InpRegimeSmaLen, sym);
      return true;
   }

   string blkReason = "";
   if(IsAntiHedgeBlocked(sym, otype, blkReason))
   {
      PrintFormat("[%s] Blocked by Anti-Hedge Guard: %s", tag, blkReason);
      return true;
   }

   string newsEv = "";
   if(IsHighImpactNewsWindow(newsEv))
   {
      PrintFormat("[%s] Skipped entry near High-Impact News (%s, +/- %d min).", tag, newsEv, InpNewsBufferMin);
      return true;
   }

   int digits = (int)SymbolInfoInteger(sym, SYMBOL_DIGITS);
   double ask = SymbolInfoDouble(sym, SYMBOL_ASK);
   double bid = SymbolInfoDouble(sym, SYMBOL_BID);
   if(ask <= 0.0 || bid <= 0.0) return true;

   if(InpMaxSpreadRiskFrac > 0.0 && riskDist > 0.0 && (ask - bid) > riskDist * InpMaxSpreadRiskFrac)
   {
      PrintFormat("[%s] Rollover/Wide Spread Guard on %s: spread=%.5f > %.2fx riskDist=%.5f. Skipped.",
                  tag, sym, (ask - bid), InpMaxSpreadRiskFrac, riskDist);
      return true;
   }

   double ep = (otype == ORDER_TYPE_BUY) ? ask : bid;
   double sl = (otype == ORDER_TYPE_BUY) ? (ep - riskDist) : (ep + riskDist);
   double tp = 0.0;
   if(rrTarget > 0.0)
      tp = (otype == ORDER_TYPE_BUY) ? (ep + rrTarget * riskDist) : (ep - rrTarget * riskDist);
   sl = NormalizeDouble(sl, digits);
   tp = (tp > 0.0) ? NormalizeDouble(tp, digits) : 0.0;

   double minStopPts = (double)SymbolInfoInteger(sym, SYMBOL_TRADE_STOPS_LEVEL) * SymbolInfoDouble(sym, SYMBOL_POINT);
   if(MathAbs(ep - sl) <= minStopPts || (tp > 0.0 && MathAbs(tp - ep) <= minStopPts))
   {
      PrintFormat("[%s] Stop/TP inside broker StopsLevel on %s. Skipped.", tag, sym);
      return true;
   }

   double riskUsd = GetRiskDollars(baseWeight * regimeMult);
   double lots = CalcLotsByRisk(sym, otype, ep, sl, riskUsd);
   if(lots <= 0.0)
   {
      PrintFormat("[%s] Calculated lots=0 on %s (Risk=$%.2f, Dist=%.5f).", tag, sym, riskUsd, riskDist);
      return true;
   }

   if(InpCheckFreeMargin)
   {
      double marginReq = 0.0;
      if(OrderCalcMargin(otype, sym, lots, ep, marginReq) && marginReq > 0.0)
      {
         double freeM = AccountInfoDouble(ACCOUNT_MARGIN_FREE);
         if(freeM < marginReq * 1.05)
         {
            PrintFormat("[%s] Insufficient FreeMargin on %s for %.2f lots (Req=$%.2f, Free=$%.2f).", tag, sym, lots, marginReq, freeM);
            return true;
         }
      }
   }

   g_trade.SetExpertMagicNumber(magic);
   g_trade.SetDeviationInPoints(50);
   bool ok = (otype == ORDER_TYPE_BUY)
             ? g_trade.Buy(lots, sym, 0.0, sl, tp, tag)
             : g_trade.Sell(lots, sym, 0.0, sl, tp, tag);

   if(ok)
   {
      PrintFormat("[%s] Opened %s %.2f lots on %s @ ~%.*f SL=%.*f TP=%.*f (Risk ~$%.2f)",
                  tag, (otype == ORDER_TYPE_BUY ? "BUY" : "SELL"), lots, sym, digits, ep, digits, sl, digits, tp, riskUsd);
      return true;
   }
   uint ret = g_trade.ResultRetcode();
   if(ret == TRADE_RETCODE_MARKET_CLOSED)
      return false;
   PrintFormat("[%s] OrderSend failed on %s: ret=%d %s", tag, sym, ret, g_trade.ResultRetcodeDescription());
   return true;
}

//+------------------------------------------------------------------+
//| Helper: Process Standard EMA Crossover Engine                    |
//+------------------------------------------------------------------+
void ProcessEmaEngine(const string sym, ENUM_TIMEFRAMES tf, int hFast, int hSlow, int hAtr,
                      double minRisk, double rrTarget, double baseWeight, bool longOnly, bool useSwingSL,
                      int maxHoldBars, long magic, datetime &lastBar, const string tag)
{
   if(sym == "" || hFast == INVALID_HANDLE || hSlow == INVALID_HANDLE) return;

   datetime curBar = iTime(sym, tf, 0);
   if(curBar == 0 || curBar == lastBar) return;
   if(!IsMarketSessionOpen(sym)) return;

   CheckBarMaxHold(sym, tf, magic, maxHoldBars);
   if(CountPositions(magic) > 0) { lastBar = curBar; return; }

   double ef[], es[];
   ArraySetAsSeries(ef, true);
   ArraySetAsSeries(es, true);
   if(CopyBuffer(hFast, 0, 0, 3, ef) < 3 || CopyBuffer(hSlow, 0, 0, 3, es) < 3) return;

   bool bull = (ef[2] <= es[2]) && (ef[1] > es[1]);
   bool bear = (ef[2] >= es[2]) && (ef[1] < es[1]);
   if(!bull && !bear) { lastBar = curBar; return; }
   if(longOnly && !bull) { lastBar = curBar; return; }

   double risk = 0.0;
   if(useSwingSL)
   {
      int idxLow = iLowest(sym, tf, MODE_LOW, 5, 1);
      if(idxLow < 0) return;
      double swLow = iLow(sym, tf, idxLow);
      double ask = SymbolInfoDouble(sym, SYMBOL_ASK);
      risk = MathMax(ask - swLow, minRisk);
   }
   else
   {
      if(hAtr == INVALID_HANDLE) return;
      double atr[];
      ArraySetAsSeries(atr, true);
      if(CopyBuffer(hAtr, 0, 0, 2, atr) < 2) return;
      risk = MathMax(2.0 * atr[1], minRisk);
   }

   if(OpenMarketTrade(sym, bull ? ORDER_TYPE_BUY : ORDER_TYPE_SELL, risk, rrTarget, baseWeight, magic, tag))
      lastBar = curBar;
}

//+------------------------------------------------------------------+
//| Engine 8: NQ 4H Range-Regime BB(25, 2.50) + ADX(14)<25 Mean Rev  |
//+------------------------------------------------------------------+
void ProcessNQMeanReversion()
{
   if(!InpEnable_NQ_MR || g_symNQ == "" || g_hNQMR_Bands == INVALID_HANDLE ||
      g_hNQMR_Adx == INVALID_HANDLE || g_hNQMR_Atr == INVALID_HANDLE) return;

   datetime curBar = iTime(g_symNQ, PERIOD_H4, 0);
   if(curBar == 0 || curBar == g_lastBar_NQ_MR) return;
   if(!IsMarketSessionOpen(g_symNQ)) return;

   CheckBarMaxHold(g_symNQ, PERIOD_H4, MAGIC_NQ_MR, 300);
   if(CountPositions(MAGIC_NQ_MR) > 0) { g_lastBar_NQ_MR = curBar; return; }

   double bbUp[], bbLo[], adx[], atr[];
   ArraySetAsSeries(bbUp, true);
   ArraySetAsSeries(bbLo, true);
   ArraySetAsSeries(adx, true);
   ArraySetAsSeries(atr, true);

   if(CopyBuffer(g_hNQMR_Bands, 1, 0, 2, bbUp) < 2) return;
   if(CopyBuffer(g_hNQMR_Bands, 2, 0, 2, bbLo) < 2) return;
   if(CopyBuffer(g_hNQMR_Adx,   0, 0, 2, adx)  < 2) return;
   if(CopyBuffer(g_hNQMR_Atr,   0, 0, 2, atr)  < 2) return;

   if(adx[1] >= 25.0) { g_lastBar_NQ_MR = curBar; return; }

   double cl1 = iClose(g_symNQ, PERIOD_H4, 1);
   if(cl1 <= 0.0) return;

   bool bull = (cl1 < bbLo[1]);
   bool bear = (cl1 > bbUp[1]);
   if(!bull && !bear) { g_lastBar_NQ_MR = curBar; return; }

   double risk = MathMax(2.5 * atr[1], 5.0);
   if(OpenMarketTrade(g_symNQ, bull ? ORDER_TYPE_BUY : ORDER_TYPE_SELL, risk, 3.0, 0.0015, MAGIC_NQ_MR, "E8_NQ_4h_BB"))
      g_lastBar_NQ_MR = curBar;
}

//+------------------------------------------------------------------+
//| Engine 9: Gold 1H BB(30, 1.75) Snap-Back + SMA(200) Trend Filter |
//+------------------------------------------------------------------+
void ProcessXAUMeanReversion()
{
   if(!InpEnable_XAU_MR || g_symGold == "" || g_hXAUMR_Bands == INVALID_HANDLE ||
      g_hXAUMR_Sma200 == INVALID_HANDLE || g_hXAUMR_Atr == INVALID_HANDLE) return;

   datetime curBar = iTime(g_symGold, PERIOD_H1, 0);
   if(curBar == 0 || curBar == g_lastBar_XAU_MR) return;
   if(!IsMarketSessionOpen(g_symGold)) return;

   CheckBarMaxHold(g_symGold, PERIOD_H1, MAGIC_XAU_MR, 300);
   if(CountPositions(MAGIC_XAU_MR) > 0) { g_lastBar_XAU_MR = curBar; return; }

   double bbUp[], bbLo[], sma[], atr[];
   ArraySetAsSeries(bbUp, true);
   ArraySetAsSeries(bbLo, true);
   ArraySetAsSeries(sma, true);
   ArraySetAsSeries(atr, true);

   if(CopyBuffer(g_hXAUMR_Bands,  1, 0, 3, bbUp) < 3) return;
   if(CopyBuffer(g_hXAUMR_Bands,  2, 0, 3, bbLo) < 3) return;
   if(CopyBuffer(g_hXAUMR_Sma200, 0, 0, 3, sma)  < 3) return;
   if(CopyBuffer(g_hXAUMR_Atr,    0, 0, 2, atr)  < 2) return;

   double cl1 = iClose(g_symGold, PERIOD_H1, 1);
   double cl2 = iClose(g_symGold, PERIOD_H1, 2);
   if(cl1 <= 0.0 || cl2 <= 0.0) return;

   bool bull = (cl2 < bbLo[2]) && (cl1 >= bbLo[1]) && (cl1 > sma[1]);
   bool bear = (cl2 > bbUp[2]) && (cl1 <= bbUp[1]) && (cl1 < sma[1]);
   if(!bull && !bear) { g_lastBar_XAU_MR = curBar; return; }

   double risk = MathMax(3.0 * atr[1], 2.0);
   if(OpenMarketTrade(g_symGold, bull ? ORDER_TYPE_BUY : ORDER_TYPE_SELL, risk, 3.0, 0.0015, MAGIC_XAU_MR, "E9_XAU_1h_BB"))
      g_lastBar_XAU_MR = curBar;
}

//+------------------------------------------------------------------+
//| Engine 10: SPX 4H BB(30, 2.50) Snap-Back Both-Dirs 2RR           |
//+------------------------------------------------------------------+
void ProcessSPXMeanReversion()
{
   if(!InpEnable_SPX_MR || g_symSPX == "" || g_hSPXMR_Bands == INVALID_HANDLE ||
      g_hSPXMR_Atr == INVALID_HANDLE) return;

   datetime curBar = iTime(g_symSPX, PERIOD_H4, 0);
   if(curBar == 0 || curBar == g_lastBar_SPX_MR) return;
   if(!IsMarketSessionOpen(g_symSPX)) return;

   CheckBarMaxHold(g_symSPX, PERIOD_H4, MAGIC_SPX_MR, 300);
   if(CountPositions(MAGIC_SPX_MR) > 0) { g_lastBar_SPX_MR = curBar; return; }

   double bbUp[], bbLo[], atr[];
   ArraySetAsSeries(bbUp, true);
   ArraySetAsSeries(bbLo, true);
   ArraySetAsSeries(atr, true);

   if(CopyBuffer(g_hSPXMR_Bands, 1, 0, 3, bbUp) < 3) return;
   if(CopyBuffer(g_hSPXMR_Bands, 2, 0, 3, bbLo) < 3) return;
   if(CopyBuffer(g_hSPXMR_Atr,   0, 0, 2, atr)  < 2) return;

   double cl1 = iClose(g_symSPX, PERIOD_H4, 1);
   double cl2 = iClose(g_symSPX, PERIOD_H4, 2);
   if(cl1 <= 0.0 || cl2 <= 0.0) return;

   bool bull = (cl2 < bbLo[2]) && (cl1 >= bbLo[1]);
   bool bear = (cl2 > bbUp[2]) && (cl1 <= bbUp[1]);
   if(!bull && !bear) { g_lastBar_SPX_MR = curBar; return; }

   double risk = MathMax(2.5 * atr[1], 2.0);
   if(OpenMarketTrade(g_symSPX, bull ? ORDER_TYPE_BUY : ORDER_TYPE_SELL, risk, 2.0, 0.0015, MAGIC_SPX_MR, "E10_SPX_4h_BB"))
      g_lastBar_SPX_MR = curBar;
}

//+------------------------------------------------------------------+
//| Engine 1: Gold Daily Manipulation (D1 Outside Bar + 50% Limit)   |
//+------------------------------------------------------------------+
void ProcessGoldManipulation()
{
   if(!InpEnable_GM || g_symGold == "" || g_hGM_Ema20 == INVALID_HANDLE || g_hGM_Ema50 == INVALID_HANDLE) return;

   datetime curD1 = iTime(g_symGold, PERIOD_D1, 0);
   if(curD1 == 0 || curD1 == g_lastBar_GM) return;
   if(!IsMarketSessionOpen(g_symGold)) return;

   if(CountPositions(MAGIC_GM) > 0 || CountPendingOrders(MAGIC_GM) > 0) { g_lastBar_GM = curD1; return; }

   double h1 = iHigh(g_symGold, PERIOD_D1, 1), l1 = iLow(g_symGold, PERIOD_D1, 1);
   double o1 = iOpen(g_symGold, PERIOD_D1, 1), c1 = iClose(g_symGold, PERIOD_D1, 1);
   double h2 = iHigh(g_symGold, PERIOD_D1, 2), l2 = iLow(g_symGold, PERIOD_D1, 2);
   if(h1 <= 0 || h2 <= 0) return;

   bool isOutside = (l1 < l2) && (h1 > h2);
   if(!isOutside) { g_lastBar_GM = curD1; return; }

   double e20[], e50[];
   ArraySetAsSeries(e20, true);
   ArraySetAsSeries(e50, true);
   if(CopyBuffer(g_hGM_Ema20, 0, 0, 2, e20) < 2 || CopyBuffer(g_hGM_Ema50, 0, 0, 2, e50) < 2) return;

   bool bullSig = (c1 > o1) && (e20[1] >= e50[1]);
   bool bearSig = (c1 < o1) && (e20[1] <= e50[1]);
   if(!bullSig && !bearSig) { g_lastBar_GM = curD1; return; }

   int digits = (int)SymbolInfoInteger(g_symGold, SYMBOL_DIGITS);
   double entryP = NormalizeDouble((h1 + l1) * 0.5, digits);
   double slP    = NormalizeDouble(bullSig ? l1 : h1, digits);
   double riskPts = MathAbs(entryP - slP);
   if(riskPts < 0.50) { g_lastBar_GM = curD1; return; }

   double tpP = NormalizeDouble(bullSig ? (entryP + 2.0 * riskPts) : (entryP - 2.0 * riskPts), digits);
   double ask = SymbolInfoDouble(g_symGold, SYMBOL_ASK);
   double bid = SymbolInfoDouble(g_symGold, SYMBOL_BID);
   double minDist = (double)SymbolInfoInteger(g_symGold, SYMBOL_TRADE_STOPS_LEVEL) * SymbolInfoDouble(g_symGold, SYMBOL_POINT);

   ENUM_ORDER_TYPE calcType = bullSig ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
   double regimeMult = GetRegimeRiskMult(g_symGold, calcType, MAGIC_GM);
   if(regimeMult <= 0.0)
   {
      PrintFormat("[E1_GM] Skipped by R5 Prop-Shield (counter D1 SMA%d).", InpRegimeSmaLen);
      g_lastBar_GM = curD1;
      return;
   }
   double riskUsd = GetRiskDollars(0.0035 * regimeMult);
   string blkReason = "";
   if(IsAntiHedgeBlocked(g_symGold, calcType, blkReason))
   {
      PrintFormat("[E1_GM] Blocked by Anti-Hedge Guard: %s", blkReason);
      g_lastBar_GM = curD1;
      return;
   }
   string newsEv = "";
   if(IsHighImpactNewsWindow(newsEv))
   {
      PrintFormat("[E1_GM] Skipped limit placement near High-Impact News (%s).", newsEv);
      g_lastBar_GM = curD1;
      return;
   }
   double lots = CalcLotsByRisk(g_symGold, calcType, entryP, slP, riskUsd);
   if(lots <= 0.0) { g_lastBar_GM = curD1; return; }

   if(bullSig && entryP >= ask - minDist)
   {
      PrintFormat("[E1_GM] 50%% BuyLimit %.2f >= Ask %.2f — skipping invalid limit placement.", entryP, ask);
      g_lastBar_GM = curD1;
      return;
   }
   if(!bullSig && entryP <= bid + minDist)
   {
      PrintFormat("[E1_GM] 50%% SellLimit %.2f <= Bid %.2f — skipping invalid limit placement.", entryP, bid);
      g_lastBar_GM = curD1;
      return;
   }

   datetime expiry = TimeCurrent() + 72 * 3600;
   g_trade.SetExpertMagicNumber(MAGIC_GM);
   bool ok = bullSig
             ? g_trade.BuyLimit(lots, entryP, g_symGold, slP, tpP, ORDER_TIME_SPECIFIED, expiry, "E1_GoldManip")
             : g_trade.SellLimit(lots, entryP, g_symGold, slP, tpP, ORDER_TIME_SPECIFIED, expiry, "E1_GoldManip");

   if(ok)
   {
      g_lastBar_GM = curD1;
      PrintFormat("[E1_GM] Placed %s %.2f lots on %s @ %.2f SL=%.2f TP=%.2f (Exp 72h)",
                  (bullSig ? "BUY_LIMIT" : "SELL_LIMIT"), lots, g_symGold, entryP, slP, tpP);
   }
   else
   {
      uint ret = g_trade.ResultRetcode();
      if(ret == TRADE_RETCODE_MARKET_CLOSED) return; // retry once broker D1 session opens
      g_lastBar_GM = curD1;
      PrintFormat("[E1_GM] Limit failed: ret=%d %s", ret, g_trade.ResultRetcodeDescription());
   }
}

//+------------------------------------------------------------------+
//| Helper: Process Keltner Channel Breakout Engine (C1 / C2)        |
//|   Exact parity w/ Python: Close crosses outside EMA +/- k * ATR  |
//+------------------------------------------------------------------+
void ProcessKeltnerBreakoutEngine(const string sym, ENUM_TIMEFRAMES tf, int hEma, int hAtr,
                                  double kMult, double slAtrMult, double minSlPct, double rrTarget,
                                  double baseWeight, bool longOnly, long magic, datetime &lastBar, const string tag)
{
   if(sym == "" || hEma == INVALID_HANDLE || hAtr == INVALID_HANDLE) return;

   datetime curBar = iTime(sym, tf, 0);
   if(curBar == 0 || curBar == lastBar) return;
   if(!IsMarketSessionOpen(sym)) return;

   if(CountPositions(magic) > 0) { lastBar = curBar; return; }

   double ema[], atr[];
   ArraySetAsSeries(ema, true);
   ArraySetAsSeries(atr, true);
   if(CopyBuffer(hEma, 0, 0, 3, ema) < 3 || CopyBuffer(hAtr, 0, 0, 3, atr) < 3) return;

   double cl1 = iClose(sym, tf, 1);
   double cl2 = iClose(sym, tf, 2);
   if(cl1 <= 0.0 || cl2 <= 0.0) return;

   double up1 = ema[1] + kMult * atr[1];
   double up2 = ema[2] + kMult * atr[2];
   double dn1 = ema[1] - kMult * atr[1];
   double dn2 = ema[2] - kMult * atr[2];

   bool bull = (cl2 <= up2) && (cl1 > up1);
   bool bear = (!longOnly) && (cl2 >= dn2) && (cl1 < dn1);
   if(!bull && !bear) { lastBar = curBar; return; }

   double op0 = iOpen(sym, tf, 0);
   if(op0 <= 0.0) op0 = SymbolInfoDouble(sym, SYMBOL_BID);
   double risk = MathMax(slAtrMult * atr[1], op0 * minSlPct);

   if(OpenMarketTrade(sym, bull ? ORDER_TYPE_BUY : ORDER_TYPE_SELL, risk, rrTarget, baseWeight, magic, tag))
      lastBar = curBar;
}

//+------------------------------------------------------------------+
//| Helper: Timezone Conversion (Broker Server -> UTC -> New York)   |
//+------------------------------------------------------------------+
int CalcNthSundayDay(int year, int mon, int nth)
{
   MqlDateTime dt;
   ZeroMemory(dt);
   dt.year = year; dt.mon = mon; dt.day = 1;
   datetime t1 = StructToTime(dt);
   TimeToStruct(t1, dt);
   int firstSun = 1 + ((7 - dt.day_of_week) % 7);
   return firstSun + (nth - 1) * 7;
}

int CalcLastSundayDay(int year, int mon, int daysInMon)
{
   MqlDateTime dt;
   ZeroMemory(dt);
   dt.year = year; dt.mon = mon; dt.day = daysInMon;
   datetime tEnd = StructToTime(dt);
   TimeToStruct(tEnd, dt);
   return daysInMon - dt.day_of_week;
}

bool IsUsDstAtUtc(datetime utcTime)
{
   MqlDateTime dt;
   TimeToStruct(utcTime, dt);
   MqlDateTime ds; ZeroMemory(ds);
   ds.year = dt.year; ds.mon = 3; ds.day = CalcNthSundayDay(dt.year, 3, 2); ds.hour = 7;
   datetime tStart = StructToTime(ds);
   ds.mon = 11; ds.day = CalcNthSundayDay(dt.year, 11, 1); ds.hour = 6;
   datetime tEnd = StructToTime(ds);
   return (utcTime >= tStart && utcTime < tEnd);
}

bool IsEuDstAtUtc(datetime utcTime)
{
   MqlDateTime dt;
   TimeToStruct(utcTime, dt);
   MqlDateTime ds; ZeroMemory(ds);
   ds.year = dt.year; ds.mon = 3; ds.day = CalcLastSundayDay(dt.year, 3, 31); ds.hour = 1;
   datetime tStart = StructToTime(ds);
   ds.mon = 10; ds.day = CalcLastSundayDay(dt.year, 10, 31); ds.hour = 1;
   datetime tEnd = StructToTime(ds);
   return (utcTime >= tStart && utcTime < tEnd);
}

datetime ServerToNyTime(datetime srvTime)
{
   datetime utcApprox = srvTime - InpBrokerUtcWinter * 3600;
   int srvDstSec = 0;
   if(InpBrokerDstRule == 1 && IsUsDstAtUtc(utcApprox)) srvDstSec = 3600;
   else if(InpBrokerDstRule == 2 && IsEuDstAtUtc(utcApprox)) srvDstSec = 3600;
   datetime utc = srvTime - (InpBrokerUtcWinter * 3600 + srvDstSec);
   int nyOffset = IsUsDstAtUtc(utc) ? (-4 * 3600) : (-5 * 3600);
   return utc + nyOffset;
}

//+------------------------------------------------------------------+
//| Rebuild 14-Full-Session Causal Noise Boundary & Today Gap/Open   |
//+------------------------------------------------------------------+
void RebuildNqErSessionCache(int todayNyYmd)
{
   ArrayInitialize(g_nqer_mNoise, 0.0);
   g_nqer_todayOp0930 = 0.0;
   g_nqer_prevCl1600  = 0.0;

   MqlRates rates[];
   ArraySetAsSeries(rates, false); // chronological: 0 = oldest, n-1 = current forming bar
   int got = CopyRates(g_symNQ, PERIOD_M5, 0, 8500, rates);
   if(got < 500) return;

   int    dayYmd[];
   double dayOp930[];
   double dayCl1600[];
   int    dayRthCnt[];
   double daySlotClose[]; // flattened [dayIdx * 289 + slot]

   int maxDays = 40;
   ArrayResize(dayYmd, maxDays);
   ArrayResize(dayOp930, maxDays);
   ArrayResize(dayCl1600, maxDays);
   ArrayResize(dayRthCnt, maxDays);
   ArrayResize(daySlotClose, maxDays * 289);
   ArrayInitialize(dayYmd, 0);
   ArrayInitialize(dayOp930, 0.0);
   ArrayInitialize(dayCl1600, 0.0);
   ArrayInitialize(dayRthCnt, 0);
   ArrayInitialize(daySlotClose, 0.0);

   int numDays = 0;
   int curIdx  = -1;
   int prevYmd = -1;

   // Exclude forming bar rates[got - 1]
   for(int i = 0; i < got - 1; i++)
   {
      datetime nyOpen = ServerToNyTime(rates[i].time);
      MqlDateTime dt;
      TimeToStruct(nyOpen, dt);
      int ymd = dt.year * 10000 + dt.mon * 100 + dt.day;
      int openMin = dt.hour * 60 + dt.min;

      if(ymd != prevYmd)
      {
         prevYmd = ymd;
         if(numDays < maxDays)
         {
            curIdx = numDays++;
            dayYmd[curIdx] = ymd;
         }
         else
         {
            // shift older out
            for(int d = 0; d < maxDays - 1; d++)
            {
               dayYmd[d] = dayYmd[d+1];
               dayOp930[d] = dayOp930[d+1];
               dayCl1600[d] = dayCl1600[d+1];
               dayRthCnt[d] = dayRthCnt[d+1];
               for(int s = 114; s <= 192; s++)
                  daySlotClose[d * 289 + s] = daySlotClose[(d+1) * 289 + s];
            }
            curIdx = maxDays - 1;
            dayYmd[curIdx] = ymd; dayOp930[curIdx] = 0.0; dayCl1600[curIdx] = 0.0; dayRthCnt[curIdx] = 0;
            for(int s = 114; s <= 192; s++) daySlotClose[curIdx * 289 + s] = 0.0;
         }
      }
      if(curIdx < 0) continue;

      if(openMin == 570 && dayOp930[curIdx] <= 0.0)
         dayOp930[curIdx] = rates[i].open;
      if(openMin >= 570 && openMin < 960)
         dayRthCnt[curIdx]++;
      if(openMin == 955)
         dayCl1600[curIdx] = rates[i].close;

      int closeMin = openMin + 5;
      if(closeMin >= 580 && closeMin <= 955 && (closeMin % 5 == 0))
         daySlotClose[curIdx * 289 + (closeMin / 5)] = rates[i].close;
   }

   // Extract today's 09:30 NY open (even if still forming bar started at 09:30 NY!)
   datetime nyLastBar = ServerToNyTime(rates[got - 1].time);
   MqlDateTime dtl; TimeToStruct(nyLastBar, dtl);
   if((dtl.year * 10000 + dtl.mon * 100 + dtl.day) == todayNyYmd && (dtl.hour * 60 + dtl.min) == 570)
   {
      if(curIdx >= 0 && dayYmd[curIdx] == todayNyYmd && dayOp930[curIdx] <= 0.0)
         dayOp930[curIdx] = rates[got - 1].open;
      else if(g_nqer_todayOp0930 <= 0.0)
         g_nqer_todayOp0930 = rates[got - 1].open;
   }

   int fullIdx[];
   ArrayResize(fullIdx, 0);
   for(int d = 0; d < numDays; d++)
   {
      if(dayYmd[d] == todayNyYmd)
      {
         if(dayOp930[d] > 0.0) g_nqer_todayOp0930 = dayOp930[d];
         continue;
      }
      if(dayYmd[d] < todayNyYmd && dayOp930[d] > 0.0 && dayCl1600[d] > 0.0 && dayRthCnt[d] >= 66)
      {
         int sz = ArraySize(fullIdx);
         ArrayResize(fullIdx, sz + 1);
         fullIdx[sz] = d;
      }
   }

   int nFull = ArraySize(fullIdx);
   if(nFull < 14) return;
   g_nqer_prevCl1600 = dayCl1600[fullIdx[nFull - 1]];

   for(int slot = 116; slot <= 191; slot++)
   {
      double sumAbs = 0.0;
      int cnt = 0;
      for(int k = nFull - 14; k < nFull; k++)
      {
         int di = fullIdx[k];
         double clS = daySlotClose[di * 289 + slot];
         if(clS > 0.0 && dayOp930[di] > 0.0)
         {
            sumAbs += MathAbs(clS / dayOp930[di] - 1.0);
            cnt++;
         }
      }
      if(cnt >= 14)
         g_nqer_mNoise[slot] = sumAbs / 14.0;
   }
   g_nqer_cache_ymd = todayNyYmd;
}

double CalcNqM5Atr14Sma(const string sym)
{
   double sumTr = 0.0;
   for(int k = 1; k <= 14; k++)
   {
      double hi = iHigh(sym, PERIOD_M5, k);
      double lo = iLow(sym, PERIOD_M5, k);
      double pc = iClose(sym, PERIOD_M5, k + 1);
      if(hi <= 0.0 || lo <= 0.0 || pc <= 0.0) return 0.0;
      double tr = MathMax(hi - lo, MathMax(MathAbs(hi - pc), MathAbs(lo - pc)));
      sumTr += tr;
   }
   return sumTr / 14.0;
}

double CalcNqM5Er20(const string sym)
{
   double cl1 = iClose(sym, PERIOD_M5, 1);
   double cl21 = iClose(sym, PERIOD_M5, 21);
   if(cl1 <= 0.0 || cl21 <= 0.0) return 0.0;
   double netChg = MathAbs(cl1 - cl21);
   double sumAbs = 0.0;
   for(int k = 1; k <= 20; k++)
   {
      double ca = iClose(sym, PERIOD_M5, k);
      double cb = iClose(sym, PERIOD_M5, k + 1);
      if(ca <= 0.0 || cb <= 0.0) return 0.0;
      sumAbs += MathAbs(ca - cb);
   }
   return (sumAbs > 0.0) ? (netChg / sumAbs) : 0.0;
}

//+------------------------------------------------------------------+
//| Engine 12 (N1): NQ M5 Noise-ER20 + Cash Gap Alignment            |
//+------------------------------------------------------------------+
void ProcessNQNoiseER20()
{
   if(!InpEnable_NQ_ER || g_symNQ == "" || g_hNQER_Ema16 == INVALID_HANDLE) return;

   datetime nyNow = ServerToNyTime(TimeCurrent());
   MqlDateTime dtNow;
   TimeToStruct(nyNow, dtNow);
   int todayYmd = dtNow.year * 10000 + dtNow.mon * 100 + dtNow.day;
   int nyMinNow = dtNow.hour * 60 + dtNow.min;
   string pfx = GetGvPrefix();

   // Reset arming on new NY session date
   if(todayYmd != g_nqer_ymd)
   {
      g_nqer_ymd       = todayYmd;
      g_nqer_armed     = true;
      g_nqer_cache_ymd = -1;
      GlobalVariableSet(pfx + "NQER_YMD", (double)g_nqer_ymd);
      GlobalVariableSet(pfx + "NQER_ARM", 1.0);
   }

   int openCnt = CountPositions(MAGIC_NQ_ER);

   // 1. Forced EOD exit from 15:55 NY (zero overnight swap)
   if(openCnt > 0 && nyMinNow >= 955 && IsMarketSessionOpen(g_symNQ))
   {
      for(int i = PositionsTotal() - 1; i >= 0; i--)
      {
         if(g_pos.SelectByIndex(i) && g_pos.Magic() == MAGIC_NQ_ER && g_pos.Symbol() == g_symNQ)
         {
            g_trade.SetExpertMagicNumber(MAGIC_NQ_ER);
            if(g_trade.PositionClose(g_pos.Ticket()))
            {
               PrintFormat("[N1_NQ_M5_ER20] EOD Flatten at %02d:%02d NY (#%I64u).", dtNow.hour, dtNow.min, g_pos.Ticket());
               g_nqer_extreme = 0.0;
               GlobalVariableSet(pfx + "NQER_EXT", 0.0);
            }
         }
      }
      return;
   }

   // 2. Track live post-entry bid/ask extreme continuously while position is open
   if(openCnt > 0)
   {
      double bid = SymbolInfoDouble(g_symNQ, SYMBOL_BID);
      for(int i = PositionsTotal() - 1; i >= 0; i--)
      {
         if(g_pos.SelectByIndex(i) && g_pos.Magic() == MAGIC_NQ_ER && g_pos.Symbol() == g_symNQ)
         {
            if(g_nqer_extreme <= 0.0) g_nqer_extreme = g_pos.PriceOpen();
            if(g_pos.PositionType() == POSITION_TYPE_BUY && bid > g_nqer_extreme)
               g_nqer_extreme = bid;
            else if(g_pos.PositionType() == POSITION_TYPE_SELL && bid > 0.0 && bid < g_nqer_extreme)
               g_nqer_extreme = bid;
            break;
         }
      }
   }

   // 3. M5 boundary events (Trailing Stop update, Inside-Channel Rearm, and Entry Signal)
   datetime curBar = iTime(g_symNQ, PERIOD_M5, 0);
   if(curBar == 0 || curBar == g_lastBar_NQ_ER) return;
   if(!IsMarketSessionOpen(g_symNQ)) return;

   double atr14 = CalcNqM5Atr14Sma(g_symNQ);
   int digits = (int)SymbolInfoInteger(g_symNQ, SYMBOL_DIGITS);

   // 3a. Update 3.5 * ATR14 trailing stop strictly on completed M5 boundary (stops only tighten)
   if(openCnt > 0 && atr14 > 0.0)
   {
      double hi1 = iHigh(g_symNQ, PERIOD_M5, 1);
      double lo1 = iLow(g_symNQ, PERIOD_M5, 1);
      double minDist = (double)SymbolInfoInteger(g_symNQ, SYMBOL_TRADE_STOPS_LEVEL) * SymbolInfoDouble(g_symNQ, SYMBOL_POINT);
      double pt = SymbolInfoDouble(g_symNQ, SYMBOL_POINT);
      double bid = SymbolInfoDouble(g_symNQ, SYMBOL_BID);
      double ask = SymbolInfoDouble(g_symNQ, SYMBOL_ASK);

      for(int i = PositionsTotal() - 1; i >= 0; i--)
      {
         if(g_pos.SelectByIndex(i) && g_pos.Magic() == MAGIC_NQ_ER && g_pos.Symbol() == g_symNQ)
         {
            double curSL = g_pos.StopLoss();
            if(g_pos.PositionType() == POSITION_TYPE_BUY)
            {
               if(hi1 > g_nqer_extreme) g_nqer_extreme = hi1;
               double candSL = NormalizeDouble(g_nqer_extreme - 3.5 * atr14, digits);
               if(candSL > curSL + pt * 5.0 && candSL < bid - minDist)
               {
                  g_trade.SetExpertMagicNumber(MAGIC_NQ_ER);
                  if(g_trade.PositionModify(g_pos.Ticket(), candSL, 0.0))
                     GlobalVariableSet(pfx + "NQER_EXT", g_nqer_extreme);
               }
            }
            else
            {
               if(lo1 > 0.0 && (g_nqer_extreme <= 0.0 || lo1 < g_nqer_extreme)) g_nqer_extreme = lo1;
               double candSL = NormalizeDouble(g_nqer_extreme + 3.5 * atr14, digits);
               if((curSL <= 0.0 || candSL < curSL - pt * 5.0) && candSL > ask + minDist)
               {
                  g_trade.SetExpertMagicNumber(MAGIC_NQ_ER);
                  if(g_trade.PositionModify(g_pos.Ticket(), candSL, 0.0))
                     GlobalVariableSet(pfx + "NQER_EXT", g_nqer_extreme);
               }
            }
         }
      }
      g_lastBar_NQ_ER = curBar;
      return;
   }

   // Outside NY RTH window [09:40, 15:55): wait until session open + 09:30 open formed
   if(nyMinNow < 580 || nyMinNow >= 955)
   {
      g_lastBar_NQ_ER = curBar;
      return;
   }

   // Rebuild 14-day Noise cache once today's 09:30 NY open is available
   if(g_nqer_cache_ymd != todayYmd || g_nqer_todayOp0930 <= 0.0 || g_nqer_prevCl1600 <= 0.0)
      RebuildNqErSessionCache(todayYmd);

   if(g_nqer_todayOp0930 <= 0.0 || g_nqer_prevCl1600 <= 0.0)
   {
      g_lastBar_NQ_ER = curBar;
      return;
   }

   // Determine completed signal bar [shift=1] NY completion minute
   datetime sigCloseNy = ServerToNyTime(iTime(g_symNQ, PERIOD_M5, 1)) + 300;
   MqlDateTime dtSig;
   TimeToStruct(sigCloseNy, dtSig);
   int sigYmd = dtSig.year * 10000 + dtSig.mon * 100 + dtSig.day;
   int sigMin = dtSig.hour * 60 + dtSig.min;
   if(sigYmd != todayYmd || sigMin < 580 || sigMin > 955)
   {
      g_lastBar_NQ_ER = curBar;
      return;
   }

   int slot = sigMin / 5;
   double m = (slot >= 116 && slot <= 191) ? g_nqer_mNoise[slot] : 0.0;
   if(m <= 0.0)
   {
      g_lastBar_NQ_ER = curBar;
      return;
   }

   double upper = MathMax(g_nqer_todayOp0930, g_nqer_prevCl1600) * (1.0 + m);
   double lower = MathMin(g_nqer_todayOp0930, g_nqer_prevCl1600) * (1.0 - m);
   double cl1 = iClose(g_symNQ, PERIOD_M5, 1);

   // 3b. Rearm after inside-channel M5 close while flat
   if(!g_nqer_armed && cl1 <= upper && cl1 >= lower)
   {
      g_nqer_armed = true;
      GlobalVariableSet(pfx + "NQER_ARM", 1.0);
   }

   // 3c. Entry window: 09:40 inclusive to 15:00 exclusive NY (580 <= sigMin < 900)
   if(!g_nqer_armed || sigMin >= 900 || atr14 < 1.0)
   {
      g_lastBar_NQ_ER = curBar;
      return;
   }

   double ema16[];
   ArraySetAsSeries(ema16, true);
   if(CopyBuffer(g_hNQER_Ema16, 0, 0, 5, ema16) < 5) return;

   int hiIdx = iHighest(g_symNQ, PERIOD_M5, MODE_HIGH, 8, 2);
   int loIdx = iLowest(g_symNQ, PERIOD_M5, MODE_LOW, 8, 2);
   if(hiIdx < 0 || loIdx < 0) return;
   double hi8 = iHigh(g_symNQ, PERIOD_M5, hiIdx);
   double lo8 = iLow(g_symNQ, PERIOD_M5, loIdx);

   double er20 = CalcNqM5Er20(g_symNQ);
   double gap  = g_nqer_todayOp0930 - g_nqer_prevCl1600;
   if(er20 <= 0.40) { g_lastBar_NQ_ER = curBar; return; }

   bool bull = (gap > 0.0) && (cl1 > ema16[1]) && (ema16[1] > ema16[4]) && (cl1 > hi8) && (cl1 > upper);
   bool bear = (gap < 0.0) && (cl1 < ema16[1]) && (ema16[1] < ema16[4]) && (cl1 < lo8) && (cl1 < lower);
   if(!bull && !bear) { g_lastBar_NQ_ER = curBar; return; }

   double risk = MathMax(2.0 * atr14, 2.5);
   double weight = InpNqErRiskPct / 100.0;
   ENUM_ORDER_TYPE ot = bull ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;

   if(OpenMarketTrade(g_symNQ, ot, risk, 0.0, weight, MAGIC_NQ_ER, "N1_NQ_M5_ER20"))
   {
      g_lastBar_NQ_ER = curBar;
      if(CountPositions(MAGIC_NQ_ER) > 0)
      {
         g_nqer_armed = false;
         g_nqer_extreme = bull ? SymbolInfoDouble(g_symNQ, SYMBOL_ASK) : SymbolInfoDouble(g_symNQ, SYMBOL_BID);
         GlobalVariableSet(pfx + "NQER_ARM", 0.0);
         GlobalVariableSet(pfx + "NQER_EXT", g_nqer_extreme);
      }
   }
}

//+------------------------------------------------------------------+
//| Expert initialization                                            |
//+------------------------------------------------------------------+
int OnInit()
{
   if(AccountInfoInteger(ACCOUNT_MARGIN_MODE) != ACCOUNT_MARGIN_MODE_RETAIL_HEDGING)
      Print("WARNING: Account is not in Hedge mode! XAUUSD (E1/E3/E9), NQ (E2/E8), US500 (E5/E10), and BTCUSD (C1/C2) require Hedge mode to stay independent.");

   g_symGold = (InpEnable_GM || InpEnable_G1H || InpEnable_XAU_MR) ? ResolveSymbol(InpSymGold, "XAUUSD", "GOLD", "XAUUSD.r", "") : "";
   g_symNQ   = (InpEnable_NQ || InpEnable_NQ_MR || InpEnable_NQ_ER) ? ResolveSymbol(InpSymNQ, "NAS100", "US100", "NDX", "USTEC") : "";
   g_symDAX  = InpEnable_DAX                                         ? ResolveSymbol(InpSymDAX, "DAX30", "GER40", "DAX40", "GER30") : "";
   g_symSPX  = (InpEnable_SPX || InpEnable_SPX_MR)                   ? ResolveSymbol(InpSymSPX, "SPX500", "SP500", "US500", "") : "";
   g_symJPX  = InpEnable_JPX                                         ? ResolveSymbol(InpSymJPX, "JPN225", "NI225", "JP225", "JPXJPY") : "";
   g_symEUR  = InpEnable_EUR                                         ? ResolveSymbol(InpSymEUR, "EURUSD", "EURUSD+", "EURUSDm", "") : "";
   g_symBTC  = (InpEnable_BTC_C1 || InpEnable_BTC_C2)                ? ResolveSymbol(InpSymBTC, "BTCUSD", "BTCUSDT", "BTC/USD", "BITCOIN") : "";

   if(g_symGold != "")
   {
      g_hGM_Ema20     = iMA(g_symGold, PERIOD_D1, 20, 0, MODE_EMA, PRICE_CLOSE);
      g_hGM_Ema50     = iMA(g_symGold, PERIOD_D1, 50, 0, MODE_EMA, PRICE_CLOSE);
      g_hG1H_EmaF     = iMA(g_symGold, PERIOD_H1, 5,  0, MODE_EMA, PRICE_CLOSE);
      g_hG1H_EmaS     = iMA(g_symGold, PERIOD_H1, 35, 0, MODE_EMA, PRICE_CLOSE);
      g_hXAUMR_Bands  = iBands(g_symGold, PERIOD_H1, 30, 0, 1.75, PRICE_CLOSE);
      g_hXAUMR_Sma200 = iMA(g_symGold, PERIOD_H1, 200, 0, MODE_SMA, PRICE_CLOSE);
      g_hXAUMR_Atr    = iATR(g_symGold, PERIOD_H1, 14);
   }
   if(g_symNQ != "")
   {
      g_hNQ_EmaF    = iMA(g_symNQ, PERIOD_M15, 60,  0, MODE_EMA, PRICE_CLOSE);
      g_hNQ_EmaS    = iMA(g_symNQ, PERIOD_M15, 180, 0, MODE_EMA, PRICE_CLOSE);
      g_hNQ_Atr     = iATR(g_symNQ, PERIOD_M15, 14);
      g_hNQMR_Bands = iBands(g_symNQ, PERIOD_H4, 25, 0, 2.50, PRICE_CLOSE);
      g_hNQMR_Adx   = iADX(g_symNQ, PERIOD_H4, 14);
      g_hNQMR_Atr   = iATR(g_symNQ, PERIOD_H4, 14);
      g_hNQER_Ema16 = iMA(g_symNQ, PERIOD_M5,  16, 0, MODE_EMA, PRICE_CLOSE);
   }
   if(g_symDAX != "")
   {
      g_hDAX_EmaF = iMA(g_symDAX, PERIOD_M15, 25, 0, MODE_EMA, PRICE_CLOSE);
      g_hDAX_EmaS = iMA(g_symDAX, PERIOD_M15, 40, 0, MODE_EMA, PRICE_CLOSE);
      g_hDAX_Atr  = iATR(g_symDAX, PERIOD_M15, 14);
   }
   if(g_symSPX != "")
   {
      g_hSPX_EmaF    = iMA(g_symSPX, PERIOD_H4, 25, 0, MODE_EMA, PRICE_CLOSE);
      g_hSPX_EmaS    = iMA(g_symSPX, PERIOD_H4, 50, 0, MODE_EMA, PRICE_CLOSE);
      g_hSPX_Atr     = iATR(g_symSPX, PERIOD_H4, 14);
      g_hSPXMR_Bands = iBands(g_symSPX, PERIOD_H4, 30, 0, 2.50, PRICE_CLOSE);
      g_hSPXMR_Atr   = iATR(g_symSPX, PERIOD_H4, 14);
   }
   if(g_symJPX != "")
   {
      g_hJPX_EmaF = iMA(g_symJPX, PERIOD_M30, 5,  0, MODE_EMA, PRICE_CLOSE);
      g_hJPX_EmaS = iMA(g_symJPX, PERIOD_M30, 15, 0, MODE_EMA, PRICE_CLOSE);
      g_hJPX_Atr  = iATR(g_symJPX, PERIOD_M30, 14);
   }
   if(g_symEUR != "")
   {
      g_hEUR_EmaF = iMA(g_symEUR, PERIOD_H1, 30, 0, MODE_EMA, PRICE_CLOSE);
      g_hEUR_EmaS = iMA(g_symEUR, PERIOD_H1, 50, 0, MODE_EMA, PRICE_CLOSE);
      g_hEUR_Atr  = iATR(g_symEUR, PERIOD_H1, 14);
   }
   if(g_symBTC != "")
   {
      g_hBTC1_Ema20 = iMA(g_symBTC, PERIOD_H1, 20, 0, MODE_EMA, PRICE_CLOSE);
      g_hBTC1_Atr14 = iATR(g_symBTC, PERIOD_H1, 14);
      g_hBTC2_Ema15 = iMA(g_symBTC, PERIOD_H4, 15, 0, MODE_EMA, PRICE_CLOSE);
      g_hBTC2_Atr14 = iATR(g_symBTC, PERIOD_H4, 14);
   }

   if(g_symGold != "") { g_lastBar_GM = iTime(g_symGold, PERIOD_D1, 0); g_lastBar_G1H = iTime(g_symGold, PERIOD_H1, 0); g_lastBar_XAU_MR = iTime(g_symGold, PERIOD_H1, 0); }
   if(g_symNQ   != "") { g_lastBar_NQ = iTime(g_symNQ, PERIOD_M15, 0);  g_lastBar_NQ_MR = iTime(g_symNQ, PERIOD_H4, 0); g_lastBar_NQ_ER = iTime(g_symNQ, PERIOD_M5, 0); }
   if(g_symDAX  != "") g_lastBar_DAX = iTime(g_symDAX,  PERIOD_M15, 0);
   if(g_symSPX  != "") { g_lastBar_SPX = iTime(g_symSPX, PERIOD_H4, 0); g_lastBar_SPX_MR = iTime(g_symSPX, PERIOD_H4, 0); }
   if(g_symJPX  != "") g_lastBar_JPX = iTime(g_symJPX,  PERIOD_M30, 0);
   if(g_symEUR  != "") g_lastBar_EUR = iTime(g_symEUR,  PERIOD_H1,  0);
   if(g_symBTC  != "") { g_lastBar_BTC_C1 = iTime(g_symBTC, PERIOD_H1, 0); g_lastBar_BTC_C2 = iTime(g_symBTC, PERIOD_H4, 0); }

   // Restore persisted daily anchor from GlobalVariables so VPS restarts keep exact The5ers 00:00 cap
   MqlDateTime dt;
   TimeToStruct(TimeCurrent(), dt);
   int curYmd = dt.year * 10000 + dt.mon * 100 + dt.day;
   string pfx = GetGvPrefix();
   if(GlobalVariableCheck(pfx + "YMD") && (int)GlobalVariableGet(pfx + "YMD") == curYmd && GlobalVariableCheck(pfx + "ANCHOR"))
   {
      g_guardDayYMD    = curYmd;
      g_dayStartEquity = GlobalVariableGet(pfx + "ANCHOR");
      g_haltedToday    = (GlobalVariableCheck(pfx + "HALT") && GlobalVariableGet(pfx + "HALT") > 0.5);
   }
   else
   {
      g_guardDayYMD    = curYmd;
      g_dayStartEquity = MathMax(AccountInfoDouble(ACCOUNT_BALANCE), AccountInfoDouble(ACCOUNT_EQUITY));
      g_haltedToday    = false;
      GlobalVariableSet(pfx + "YMD", (double)g_guardDayYMD);
      GlobalVariableSet(pfx + "ANCHOR", g_dayStartEquity);
      GlobalVariableSet(pfx + "HALT", 0.0);
   }

   // Restore persisted N1 (NQ M5 Noise-ER20) daily arming & extreme
   MqlDateTime dtNyInit;
   TimeToStruct(ServerToNyTime(TimeCurrent()), dtNyInit);
   int nyYmdInit = dtNyInit.year * 10000 + dtNyInit.mon * 100 + dtNyInit.day;
   if(GlobalVariableCheck(pfx + "NQER_YMD") && (int)GlobalVariableGet(pfx + "NQER_YMD") == nyYmdInit)
   {
      g_nqer_ymd     = nyYmdInit;
      g_nqer_armed   = (!GlobalVariableCheck(pfx + "NQER_ARM") || GlobalVariableGet(pfx + "NQER_ARM") > 0.5);
      g_nqer_extreme = GlobalVariableCheck(pfx + "NQER_EXT") ? GlobalVariableGet(pfx + "NQER_EXT") : 0.0;
   }
   else
   {
      g_nqer_ymd = nyYmdInit; g_nqer_armed = true; g_nqer_extreme = 0.0;
      GlobalVariableSet(pfx + "NQER_YMD", (double)g_nqer_ymd);
      GlobalVariableSet(pfx + "NQER_ARM", 1.0);
      GlobalVariableSet(pfx + "NQER_EXT", 0.0);
   }

   EventSetTimer(5);
   PrintFormat("ConfigE 12-Engine EA v4.40 Initialized | Mult=%.2fx | Rule=%d | Regime=%d | Guard=$%.0f (Anchor=$%.2f) | Syms: Au=%s NQ=%s DAX=%s SPX=%s JPX=%s EUR=%s BTC=%s",
               GetActiveMultiplier(), (int)InpPropRuleMode, (int)InpRegimeMode, InpDailyMaxLossUsd, g_dayStartEquity,
               g_symGold, g_symNQ, g_symDAX, g_symSPX, g_symJPX, g_symEUR, g_symBTC);
   return INIT_SUCCEEDED;
}

//+------------------------------------------------------------------+
//| Expert deinitialization                                          |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
{
   EventKillTimer();
   int handles[32];
   handles[0]=g_hGM_Ema20;    handles[1]=g_hGM_Ema50;
   handles[2]=g_hNQ_EmaF;     handles[3]=g_hNQ_EmaS;     handles[4]=g_hNQ_Atr;
   handles[5]=g_hG1H_EmaF;    handles[6]=g_hG1H_EmaS;
   handles[7]=g_hDAX_EmaF;    handles[8]=g_hDAX_EmaS;    handles[9]=g_hDAX_Atr;
   handles[10]=g_hSPX_EmaF;   handles[11]=g_hSPX_EmaS;   handles[12]=g_hSPX_Atr;
   handles[13]=g_hJPX_EmaF;   handles[14]=g_hJPX_EmaS;   handles[15]=g_hJPX_Atr;
   handles[16]=g_hEUR_EmaF;   handles[17]=g_hEUR_EmaS;   handles[18]=g_hEUR_Atr;
   handles[19]=g_hNQMR_Bands; handles[20]=g_hNQMR_Adx;   handles[21]=g_hNQMR_Atr;
   handles[22]=g_hXAUMR_Bands;handles[23]=g_hXAUMR_Sma200;handles[24]=g_hXAUMR_Atr;
   handles[25]=g_hSPXMR_Bands;handles[26]=g_hSPXMR_Atr;
   handles[27]=g_hBTC1_Ema20; handles[28]=g_hBTC1_Atr14;
   handles[29]=g_hBTC2_Ema15; handles[30]=g_hBTC2_Atr14;
   handles[31]=g_hNQER_Ema16;
   for(int i = 0; i < 32; i++)
      if(handles[i] != INVALID_HANDLE) IndicatorRelease(handles[i]);
   Comment("");
}

//+------------------------------------------------------------------+
//| Check Daily Floating Loss Guard                                  |
//+------------------------------------------------------------------+
void UpdateDailyGuard()
{
   MqlDateTime dt;
   TimeToStruct(TimeCurrent(), dt);
   int ymd = dt.year * 10000 + dt.mon * 100 + dt.day;
   double eq  = AccountInfoDouble(ACCOUNT_EQUITY);
   double bal = AccountInfoDouble(ACCOUNT_BALANCE);
   string pfx = GetGvPrefix();

   if(ymd != g_guardDayYMD)
   {
      g_guardDayYMD    = ymd;
      g_dayStartEquity = MathMax(bal, eq); // Exact The5ers 00:00 High Stakes anchor: max(Balance, Equity)
      g_haltedToday    = false;
      GlobalVariableSet(pfx + "YMD", (double)g_guardDayYMD);
      GlobalVariableSet(pfx + "ANCHOR", g_dayStartEquity);
      GlobalVariableSet(pfx + "HALT", 0.0);
   }

   if(InpUseDailyLossGuard && !g_haltedToday)
   {
      double drop = g_dayStartEquity - eq;
      if(drop >= InpDailyMaxLossUsd)
      {
         g_haltedToday = true;
         GlobalVariableSet(pfx + "HALT", 1.0);
         EmergencyFlattenAll(StringFormat("Drop $%.2f >= $%.2f", drop, InpDailyMaxLossUsd));
      }
   }
}

void RunEngines()
{
   UpdateDailyGuard();
   if(g_haltedToday)
   {
      if(InpDrawDashboard)
         Comment(StringFormat("CONFIG E 10-ENGINE v4.10 | HALTED TODAY BY DAILY LOSS GUARD (Anchor=$%.0f, Eq=$%.0f)",
                 g_dayStartEquity, AccountInfoDouble(ACCOUNT_EQUITY)));
      return;
   }

   // Prevent E1 Gold pending limit fills inside prohibited High-Impact News (+/- buffer)
   string activeNewsEv = "";
   if(InpCancelPendingInNews && CountPendingOrders(MAGIC_GM) > 0 && IsHighImpactNewsWindow(activeNewsEv))
   {
      for(int i = OrdersTotal() - 1; i >= 0; i--)
      {
         if(g_ord.SelectByIndex(i) && g_ord.Magic() == MAGIC_GM)
         {
            g_trade.OrderDelete(g_ord.Ticket());
            PrintFormat("[NEWS GUARD] Deleted E1 pending limit #%I64u due to red-folder news (%s).", g_ord.Ticket(), activeNewsEv);
         }
      }
   }

   // E1: Gold Daily Manipulation (D1 outside bar -> 50% Limit, 72h expiry, 2.0R)
   ProcessGoldManipulation();

   // E2: NQ 15m EMA 60/180 10RR Long-Only (Pure TP/SL)
   if(InpEnable_NQ)
      ProcessEmaEngine(g_symNQ, PERIOD_M15, g_hNQ_EmaF, g_hNQ_EmaS, g_hNQ_Atr,
                       5.0, 10.0, 0.0015, true, false, 0, MAGIC_NQ, g_lastBar_NQ, "E2_NQ_15m");

   // E3: Gold 1H EMA 5/35 4RR Long-Only (5-bar swing SL min $2, 400-bar max hold)
   if(InpEnable_G1H)
      ProcessEmaEngine(g_symGold, PERIOD_H1, g_hG1H_EmaF, g_hG1H_EmaS, INVALID_HANDLE,
                       2.0, 4.0, 0.0015, true, true, 400, MAGIC_G1H, g_lastBar_G1H, "E3_Gold_1H");

   // E4: DAX 15m EMA 25/40 8RR Both-Dirs (2x ATR min 10pt, 960-bar / 10d max hold)
   if(InpEnable_DAX)
      ProcessEmaEngine(g_symDAX, PERIOD_M15, g_hDAX_EmaF, g_hDAX_EmaS, g_hDAX_Atr,
                       10.0, 8.0, 0.0015, false, false, 960, MAGIC_DAX, g_lastBar_DAX, "E4_DAX_15m");

   // E5: SPX 4h EMA 25/50 6RR Long-Only (2x ATR min 2pt, 90-bar / 15d max hold)
   if(InpEnable_SPX)
      ProcessEmaEngine(g_symSPX, PERIOD_H4, g_hSPX_EmaF, g_hSPX_EmaS, g_hSPX_Atr,
                       2.0, 6.0, 0.0015, true, false, 90, MAGIC_SPX, g_lastBar_SPX, "E5_SPX_4h");

   // E6: JPX 30m EMA 5/15 10RR Long-Only (Pure TP/SL, 2x ATR min 20pt)
   if(InpEnable_JPX)
      ProcessEmaEngine(g_symJPX, PERIOD_M30, g_hJPX_EmaF, g_hJPX_EmaS, g_hJPX_Atr,
                       20.0, 10.0, 0.0015, true, false, 0, MAGIC_JPX, g_lastBar_JPX, "E6_JPX_30m");

   // E7: EURUSD 1h EMA 30/50 4RR Both-Dirs (Pure TP/SL, 2x ATR min 3.0 pips / 0.00030)
   if(InpEnable_EUR)
      ProcessEmaEngine(g_symEUR, PERIOD_H1, g_hEUR_EmaF, g_hEUR_EmaS, g_hEUR_Atr,
                       0.00030, 4.0, 0.0015, false, false, 0, MAGIC_EUR, g_lastBar_EUR, "E7_EUR_1h");

   // E8: NQ 4H Range-Regime BB(25,2.50) + ADX(14)<25 3RR Both-Dirs (2.5x ATR min 5pt, 300-bar max hold)
   ProcessNQMeanReversion();

   // E9: Gold 1H BB(30,1.75) Snap-Back + SMA(200) Trend Filter 3RR Both-Dirs (3.0x ATR min $2, 300-bar max hold)
   ProcessXAUMeanReversion();

   // E10: SPX 4H BB(30,2.50) Snap-Back 2RR Both-Dirs (2.5x ATR min 2pt, 300-bar max hold)
   ProcessSPXMeanReversion();

   // C1: BTC 1H Keltner Breakout EMA(20) +/- 3.0*ATR(14) BOTH 6RR (2.0x ATR min 0.25% SL)
   if(InpEnable_BTC_C1)
      ProcessKeltnerBreakoutEngine(g_symBTC, PERIOD_H1, g_hBTC1_Ema20, g_hBTC1_Atr14,
                                   3.0, 2.0, 0.0025, 6.0, 0.0015, false, MAGIC_BTC_C1, g_lastBar_BTC_C1, "C1_BTC_1h_KC");

   // C2: BTC 4H Keltner Breakout EMA(15) +/- 3.0*ATR(14) LONG 3RR (2.0x ATR min 0.25% SL)
   if(InpEnable_BTC_C2)
      ProcessKeltnerBreakoutEngine(g_symBTC, PERIOD_H4, g_hBTC2_Ema15, g_hBTC2_Atr14,
                                   3.0, 2.0, 0.0025, 3.0, 0.0015, true, MAGIC_BTC_C2, g_lastBar_BTC_C2, "C2_BTC_4h_KC");

   // N1 (Engine 12): NQ M5 Noise-ER20 + Cash Gap Alignment (0.25% flat, 3.5xATR14 trail, 15:55 NY EOD)
   ProcessNQNoiseER20();

   if(InpDrawDashboard)
   {
      double eq = AccountInfoDouble(ACCOUNT_EQUITY);
      double gmRisk = GetRiskDollars(0.0035);
      double emaRisk = GetRiskDollars(0.0015);
      double n1Risk = GetRiskDollars(InpNqErRiskPct / 100.0);
      Comment(StringFormat(
         "CONFIG E 12-ENGINE (11E + N1 M5 NOISE-ER20 GAP) v4.40 | %s | Rule: %s | Regime: %s\n"
         "Mode Mult: %.2fx (%s) | GM: $%.0f | Base/BTC: $%.0f | N1(ER20): $%.0f | NewsGuard: %s\n"
         "Equity: $%.2f | 00:00 Anchor: $%.2f | DayDrop: $%.2f / $%.0f\n"
         "Symbols -> Gold:%s (%d+%dMR) | NQ:%s (%d+%dMR+%dN1) | DAX:%s (%d) | SPX:%s (%d+%dMR) | JPX:%s (%d) | EUR:%s (%d) | BTC:%s (%dC1+%dC2)\n"
         "Gold D1=%d pos + %d lim | N1 Armed:%s Gap:%.1f | Broker Time: %s",
         (InpMode >= MODE_5ERS_SWEET_P1 && InpMode <= MODE_5ERS_SAFE_FD ? "The5ers High Stakes" : "Prop / Personal"),
         (InpPropRuleMode == PROP_RULE_NONE ? "OFF" : (InpPropRuleMode == PROP_RULE_A ? "Rule A" : (InpPropRuleMode == PROP_RULE_B ? "Rule B (No CrossIdx/SameSym Hedge)" : "Rule C"))),
         (InpRegimeMode == REGIME_BASELINE_9E ? "Baseline" : (InpRegimeMode == REGIME_R6_SMA50_TILT ? "R6 SMA50 Tilt (1.20/0.65)" : "R5 Prop-Shield (Binary SMA50)")),
         GetActiveMultiplier(), (IsFixedCapitalMode() ? "Fixed Prop" : "Compounding"),
         gmRisk, emaRisk, n1Risk, (InpUseNewsGuard ? StringFormat("+/-%dm", InpNewsBufferMin) : "OFF"),
         eq, g_dayStartEquity, (g_dayStartEquity - eq), InpDailyMaxLossUsd,
         g_symGold, CountPositions(MAGIC_G1H), CountPositions(MAGIC_XAU_MR),
         g_symNQ, CountPositions(MAGIC_NQ), CountPositions(MAGIC_NQ_MR), CountPositions(MAGIC_NQ_ER),
         g_symDAX, CountPositions(MAGIC_DAX),
         g_symSPX, CountPositions(MAGIC_SPX), CountPositions(MAGIC_SPX_MR),
         g_symJPX, CountPositions(MAGIC_JPX), g_symEUR, CountPositions(MAGIC_EUR),
         g_symBTC, CountPositions(MAGIC_BTC_C1), CountPositions(MAGIC_BTC_C2),
         CountPositions(MAGIC_GM), CountPendingOrders(MAGIC_GM),
         (g_nqer_armed ? "YES" : "NO"), (g_nqer_todayOp0930 - g_nqer_prevCl1600), TimeToString(TimeCurrent(), TIME_DATE|TIME_MINUTES)
      ));
   }
}

void OnTick()  { RunEngines(); }
void OnTimer() { RunEngines(); }
//+------------------------------------------------------------------+
