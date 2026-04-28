#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
APEX SYNAPSE TERMINAL — تطبيق التداول الخبير (نسخة الويب)
يدعم العربية والإنجليزية | بيانات محاكاة للعرض فقط
"""

import streamlit as st
import random
import datetime
from dataclasses import dataclass
from typing import List, Tuple, Optional
import math

# ------------------------- محاكاة بيانات السوق -------------------------
MARKET_DB = {
    "XAUUSD": {"name_ar": "الذهب / دولار", "name_en": "Gold / USD", "type": "forex",
               "exchange": "OTC", "base_price": 2350.50, "trend": "bullish"},
    "CL_F":   {"name_ar": "خام غرب تكساس - آجل", "name_en": "Crude Oil WTI Futures", "type": "futures",
               "exchange": "CME", "base_price": 78.45, "trend": "volatile"},
    "ES_F":   {"name_ar": "مؤشر S&P 500 آجل", "name_en": "S&P 500 E-mini", "type": "futures",
               "exchange": "CME", "base_price": 5250.25, "trend": "sideways"},
    "2222.SR":{"name_ar": "أرامكو السعودية", "name_en": "Saudi Aramco", "type": "stock",
               "exchange": "TADAWUL", "base_price": 34.20, "trend": "bullish"},
    "EURUSD": {"name_ar": "يورو / دولار", "name_en": "EUR/USD", "type": "forex",
               "exchange": "OTC", "base_price": 1.0850, "trend": "bearish"},
    "BTCUSD": {"name_ar": "بيتكوين / دولار", "name_en": "Bitcoin / USD", "type": "crypto",
               "exchange": "CRYPTO", "base_price": 68000.00, "trend": "bullish"},
}

# قوائم الأخبار المحاكاة
AR_NEWS = [
    ("البنك المركزي السعودي يثبت الفائدة", "إيجابي", 0.8, "سوق مستقر"),
    ("أرامكو تعلن أرباحاً فصلية قياسية", "إيجابي", 0.95, "شراء"),
    ("تراجع أسعار النفط بسبب مخاوف الطلب", "سلبي", -0.7, "بيع"),
    ("الفيدرالي يلمح لخفض الفائدة قريباً", "إيجابي", 0.9, "شراء"),
    ("توترات جيوسياسية تهدد الإمدادات", "سلبي", -0.6, "احتفاظ"),
    ("الطلب على الذهب يسجل أعلى مستوى", "إيجابي", 0.85, "شراء"),
]
EN_NEWS = [
    ("Fed signals rate cuts, dollar weakens", "Positive", 0.88, "Buy"),
    ("US crude inventories drop more than expected", "Positive", 0.75, "Buy"),
    ("China PMI contracts, demand fears rise", "Negative", -0.65, "Sell"),
    ("Saudi Aramco beats profit estimates", "Positive", 0.92, "Buy"),
    ("Gold purchases by central banks hit record", "Positive", 0.82, "Buy"),
]

# ------------------------- محرك التحليل الفني -------------------------
def technical_analysis(asset: dict, price: float) -> Tuple[float, str, str]:
    """إرجاع (درجة فنية 0-100، تفسير عربي، تفسير إنجليزي)"""
    # محاكاة بسيطة تعتمد على الاتجاه
    if asset["trend"] == "bullish":
        score = random.uniform(70, 95)
        ar = "السعر فوق المتوسطات - اتجاه صاعد"
        en = "Price above MAs - uptrend confirmed"
    elif asset["trend"] == "bearish":
        score = random.uniform(10, 35)
        ar = "السعر تحت المتوسطات - اتجاه هابط"
        en = "Price below MAs - downtrend confirmed"
    else:
        score = random.uniform(40, 65)
        ar = "حركة عرضية - انتظار اختراق"
        en = "Sideways market - wait for breakout"
    return round(score, 1), ar, en

# ------------------------- محرك الأخبار -------------------------
def analyze_news(symbol: str) -> Tuple[float, List[str], str, str]:
    """إرجاع (درجة أخبار 0-100، عناوين، ملخص عربي، ملخص إنجليزي)"""
    # اختيار عشوائي مع ارتباط بسيط بالأصل
    if "2222" in symbol or "أرامكو" in symbol:
        ar_sel = [n for n in AR_NEWS if "أرامكو" in n[0] or "السعودي" in n[0]]
        en_sel = [n for n in EN_NEWS if "Aramco" in n[0] or "Saudi" in n[0]]
    elif "XAU" in symbol or "Gold" in symbol:
        ar_sel = [n for n in AR_NEWS if "ذهب" in n[0] or "فيدرالي" in n[0]]
        en_sel = [n for n in EN_NEWS if "gold" in n[0].lower() or "Fed" in n[0]]
    elif "CL" in symbol or "Oil" in symbol:
        ar_sel = [n for n in AR_NEWS if "نفط" in n[0] or "توتر" in n[0]]
        en_sel = [n for n in EN_NEWS if "crude" in n[0].lower() or "demand" in n[0].lower()]
    else:
        ar_sel = random.sample(AR_NEWS, min(2, len(AR_NEWS)))
        en_sel = random.sample(EN_NEWS, min(2, len(EN_NEWS)))
    
    all_news = ar_sel + en_sel
    if not all_news:
        return 50.0, [], "لا أخبار", "No news"
    
    # حساب الدرجة المرجحة
    weighted = sum(n[2] * n[3] for n in all_news) / len(all_news)
    score = 50 + weighted * 45  # تحويل إلى 0-100
    score = max(0, min(100, score))
    
    pos = [n[0] for n in all_news if n[2] > 0.2]
    neg = [n[0] for n in all_news if n[2] < -0.2]
    
    if score >= 70:
        ar_sum = "✅ أخبار إيجابية: " + (pos[0][:40] if pos else "")
        en_sum = "✅ Positive News: " + (pos[0][:40] if pos else "")
    elif score >= 50:
        ar_sum = "⚪ أخبار مختلطة"
        en_sum = "⚪ Mixed news"
    else:
        ar_sum = "❌ أخبار سلبية: " + (neg[0][:40] if neg else "")
        en_sum = "❌ Negative News: " + (neg[0][:40] if neg else "")
    
    return round(score, 1), [n[0] for n in all_news], ar_sum, en_sum

# ------------------------- طبقة الدمج -------------------------
def generate_signal(symbol: str) -> dict:
    """ينتج إشارة تداول كاملة"""
    asset = MARKET_DB.get(symbol)
    if not asset:
        return None
    
    # سعر حي محاكي
    price = asset["base_price"] * (1 + random.uniform(-0.02, 0.03))
    
    # تحليلات
    tech_score, tech_ar, tech_en = technical_analysis(asset, price)
    news_score, headlines, news_ar, news_en = analyze_news(symbol)
    
    # ثقة نهائية
    final_conf = round(tech_score * 0.5 + news_score * 0.5, 1)
    
    # تحديد نوع الإشارة
    if final_conf >= 70:
        signal_type = "BUY"
    elif final_conf <= 35:
        signal_type = "SELL"
    else:
        signal_type = "NO ACTION"
    
    # مستويات التداول
    atr = price * 0.015
    if signal_type == "BUY":
        sl = round(price - atr * 1.5, 2)
        tp = round(price + atr * 2.5, 2)
        rr = round(2.5/1.5, 2)
    elif signal_type == "SELL":
        sl = round(price + atr * 1.5, 2)
        tp = round(price - atr * 2.5, 2)
        rr = round(2.5/1.5, 2)
    else:
        sl = tp = rr = 0
    
    return {
        "symbol": symbol,
        "name_ar": asset["name_ar"],
        "name_en": asset["name_en"],
        "price": round(price, 2),
        "signal": signal_type,
        "confidence": final_conf,
        "tech_score": tech_score,
        "news_score": news_score,
        "entry": round(price, 2),
        "stop_loss": sl,
        "take_profit": tp,
        "risk_reward": rr,
        "tech_reason_ar": tech_ar,
        "tech_reason_en": tech_en,
        "news_summary_ar": news_ar,
        "news_summary_en": news_en,
        "headlines": headlines,
    }

# ------------------------- واجهة المستخدم -------------------------
st.set_page_config(page_title="Apex Synapse Terminal", layout="wide")

# دعم RTL للعربية
def rtl(text):
    """لتنسيق النص العربي بشكل صحيح"""
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(text))
    except:
        return text

# الشعار العلوي
st.title("🔱 Apex Synapse Terminal")
st.markdown("#### منصة التداول الذكية – توصيات عالية الدقة بالعربية والإنجليزية")
st.markdown("---")

# شريط اختيار اللغة والأصول
col1, col2 = st.columns([2, 3])
with col1:
    lang = st.selectbox("اللغة / Language", ["العربية", "English"], index=0)
with col2:
    # عرض الأصول
    symbols = list(MARKET_DB.keys())
    asset_display = [f"{s} - {MARKET_DB[s]['name_ar']}" if lang == "العربية" else f"{s} - {MARKET_DB[s]['name_en']}" for s in symbols]
    selected_display = st.selectbox("اختر الأصل / Select Asset", asset_display)
    selected_symbol = symbols[asset_display.index(selected_display)]

# زر التحليل
if st.button("🔍 تحليل الآن / Analyze Now", type="primary"):
    with st.spinner("جاري تحليل الصفقات من مصادر متعددة..."):
        result = generate_signal(selected_symbol)
    
    if not result:
        st.error("الرمز غير مدعوم")
    else:
        # --- تصميم بطاقة التوصية ---
        st.markdown("---")
        st.subheader("📊 نتيجة التحليل النهائية / Final Analysis Result")
        
        # صف البطاقة الرئيسية
        c1, c2, c3 = st.columns([2, 1.5, 2])
        with c1:
            signal_emoji = "🟢 شراء" if result["signal"] == "BUY" else ("🔴 بيع" if result["signal"] == "SELL" else "⚪ لا صفقة")
            if lang == "English":
                signal_emoji = "🟢 BUY" if result["signal"] == "BUY" else ("🔴 SELL" if result["signal"] == "SELL" else "⚪ NO TRADE")
            st.metric("الإشارة / Signal", signal_emoji)
            
            conf_color = "green" if result["confidence"] >= 70 else ("red" if result["confidence"] < 40 else "orange")
            confidence_text = f"{result['confidence']}%"
            st.markdown(f"**درجة الثقة / Confidence:** :{conf_color}[{confidence_text}]")
            
            st.write(f"**سعر الدخول / Entry:** {result['entry']}")
            if result["signal"] != "NO ACTION":
                st.write(f"**إيقاف خسارة / Stop Loss:** {result['stop_loss']}")
                st.write(f"**هدف الربح / Take Profit:** {result['take_profit']}")
                st.write(f"**نسبة المخاطرة/العائد / Risk:Reward:** 1:{result['risk_reward']}")
        
        with c2:
            st.markdown("**التحليل الفني**")
            st.progress(int(result["tech_score"]))
            if lang == "العربية":
                st.caption(result["tech_reason_ar"])
            else:
                st.caption(result["tech_reason_en"])
            
            st.markdown("**تحليل الأخبار**")
            st.progress(int(result["news_score"]))
            if lang == "العربية":
                st.caption(result["news_summary_ar"])
            else:
                st.caption(result["news_summary_en"])
        
        with c3:
            st.markdown("**🔔 مبررات التوصية**")
            if lang == "العربية":
                st.info(f"**تقني:** {result['tech_reason_ar']}")
                st.info(f"**أخباري:** {result['news_summary_ar']}")
            else:
                st.info(f"**Technical:** {result['tech_reason_en']}")
                st.info(f"**News:** {result['news_summary_en']}")
            
            if result["headlines"]:
                st.markdown("**آخر العناوين:**")
                for h in result["headlines"][:3]:
                    st.caption(f"• {h}")
        
        # خلاصة مباشرة
        st.markdown("---")
        if result["signal"] != "NO ACTION":
            st.success(f"✅ الصفقة المقترحة: {signal_emoji} على {result['name_ar'] if lang == 'العربية' else result['name_en']}")
        else:
            st.warning("⚠️ لا توجد فرصة عالية الدقة الآن – يُنصح بالانتظار")

# تذييل
st.markdown("---")
st.caption("⚠️ تنبيه: التطبيق يستخدم بيانات محاكاة للأغراض التعليمية فقط. التداول الحقيقي ينطوي على مخاطر عالية.")