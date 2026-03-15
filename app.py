import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Nifty 50 symbols
NIFTY_50_SYMBOLS = [
    "ADANIENT.NS", "ADANIPORTS.NS", "APOLLOHOSP.NS", "ASIANPAINT.NS", "AXISBANK.NS",
    "BAJAJ-AUTO.NS", "BAJFINANCE.NS", "BAJAJFINSV.NS", "BPCL.NS", "BHARTIARTL.NS",
    "BRITANNIA.NS", "CIPLA.NS", "COALINDIA.NS", "DIVISLAB.NS", "DRREDDY.NS",
    "EICHERMOT.NS", "GRASIM.NS", "HCLTECH.NS", "HDFCBANK.NS", "HDFCLIFE.NS",
    "HEROMOTOCO.NS", "HINDALCO.NS", "HINDUNILVR.NS", "ICICIBANK.NS", "ITC.NS",
    "INDUSINDBK.NS", "INFY.NS", "JSWSTEEL.NS", "KOTAKBANK.NS", "LTIM.NS",
    "LT.NS", "M&M.NS", "MARUTI.NS", "NTPC.NS", "NESTLEIND.NS",
    "ONGC.NS", "POWERGRID.NS", "RELIANCE.NS", "SBILIFE.NS", "SBIN.NS",
    "SUNPHARMA.NS", "TCS.NS", "TATACONSUM.NS", "TATAMOTORS.NS", "TATASTEEL.NS",
    "TECHM.NS", "TITAN.NS", "ULTRACEMCO.NS", "WIPRO.NS", "SHRIRAMFIN.NS"
]

INDEX = "^NSEI"  # Nifty 50 index ticker in Yahoo Finance

@st.cache_data(ttl=86400)
def fetch_data():
    end_date = datetime.now()
    start_date = end_date - timedelta(days=5*365)
    
    tickers = [INDEX] + NIFTY_50_SYMBOLS
    
    # Download data
    df = yf.download(tickers, start=start_date, end=end_date)
    
    # Extract 'Close' prices.
    try:
        data = df['Close']
    except KeyError:
        data = df

        
    return data

def main():
    st.set_page_config(layout="wide", page_title="Nifty 50 Performance (Base 100)")
    st.title("Nifty 50 & Constituents: 5-Year Performance (Base 100)")
    
    st.write("Fetching historical data for Nifty 50 and its 50 stocks... This might take a moment.")
    
    try:
        data = fetch_data()
        
        if data.empty:
            st.error("No data fetched. Please check your internet connection or try again later.")
            return

        # Forward fill to handle missing values
        data = data.ffill()
        
        # Rebase to 100: Divide each column by its first valid value and multiply by 100
        rebased_data = data.apply(lambda col: col / col.dropna().iloc[0] * 100 if not col.dropna().empty else col)
        
        # Get list of symbols for the multiselect
        symbols = [col for col in rebased_data.columns if col != INDEX]
        clean_symbols = [sym.replace('.NS', '') for sym in symbols]
        
        selected_symbols = st.multiselect(
            "Select constituents to highlight (5x bold):", 
            options=clean_symbols
        )
        highlighted_original = [sym + ".NS" for sym in selected_symbols]

        fig = go.Figure()
        
        # Add Constituents first so Nifty 50 is drawn on top
        for col in rebased_data.columns:
            if col != INDEX:
                is_selected = col in highlighted_original
                fig.add_trace(go.Scatter(
                    x=rebased_data.index,
                    y=rebased_data[col],
                    mode='lines',
                    name=str(col).replace('.NS', ''),
                    line=dict(width=5 if is_selected else 1),
                    opacity=1.0 if is_selected else 0.6,
                ))

        # Add Nifty 50 Index (Thick Line, distinct color)
        if INDEX in rebased_data.columns:
            fig.add_trace(go.Scatter(
                x=rebased_data.index,
                y=rebased_data[INDEX],
                mode='lines',
                name='NIFTY 50 HIGHLIGHT',
                line=dict(color='white', width=4)
            ))
            
        # Adjust layout
        fig.update_layout(
            height=800,
            xaxis_title="Date",
            yaxis_title="Rebased Value (Base = 100)",
            hovermode="x unified",
            template="plotly_dark",
            legend=dict(
                title="Symbols",
                yanchor="top",
                y=0.99,
                xanchor="left",
                x=1.01,
                itemsizing='constant'
            ),
            margin=dict(r=150) # Make room for legend
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        with st.expander("View Raw Rebased Data"):
            st.dataframe(rebased_data)
        
    except Exception as e:
        st.error(f"Error processing data: {str(e)}")

if __name__ == "__main__":
    main()