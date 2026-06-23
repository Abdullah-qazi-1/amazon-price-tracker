import pandas as pd
import os
from datetime import datetime
from config import DATA_FILE, EXCEL_FILE
from utils.error_handler import logger


# ============================================
# DATA SAVE & EXCEL REPORT
# ============================================

def save_to_csv(data_list):
    """Data CSV mein save karo"""
    try:
        new_df = pd.DataFrame(data_list)

        # Agar pehle se data hai toh add karo
        if os.path.exists(DATA_FILE):
            existing_df = pd.read_csv(DATA_FILE)
            final_df = pd.concat([existing_df, new_df], ignore_index=True)
        else:
            final_df = new_df

        final_df.to_csv(DATA_FILE, index=False)
        logger.info(f"Data saved to CSV: {len(data_list)} records")
        return final_df

    except Exception as e:
        logger.error(f"CSV save error: {e}")
        return None


def generate_excel_report(data_list):
    """
    Professional Excel report banao multiple sheets ke saath
    Sheet 1: Today's Data
    Sheet 2: Price History
    Sheet 3: Summary
    """
    try:
        with pd.ExcelWriter(EXCEL_FILE, engine='openpyxl') as writer:

            # ---- SHEET 1: TODAY'S DATA ----
            today_df = pd.DataFrame(data_list)
            today_df.to_excel(writer, sheet_name="Today's Prices", index=False)

            # ---- SHEET 2: FULL HISTORY ----
            if os.path.exists(DATA_FILE):
                history_df = pd.read_csv(DATA_FILE)
                history_df.to_excel(writer, sheet_name='Price History', index=False)

                # ---- SHEET 3: SUMMARY ----
                summary_data = []
                for product_name in history_df['name'].unique():
                    product_df = history_df[history_df['name'] == product_name]
                    summary_data.append({
                        'Product': product_name,
                        'Current Price': product_df['price'].iloc[-1],
                        'Lowest Price': product_df['price'].min(),
                        'Highest Price': product_df['price'].max(),
                        'Average Price': round(product_df['price'].mean(), 2),
                        'Total Records': len(product_df),
                        'First Tracked': product_df['date'].iloc[0],
                        'Last Updated': product_df['date'].iloc[-1],
                    })

                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='Summary', index=False)

        logger.info(f"Excel report generated: {EXCEL_FILE}")
        return True

    except Exception as e:
        logger.error(f"Excel generation error: {e}")
        return False


def get_previous_price(product_name):
    """Product ki pichli price lo comparison ke liye"""
    try:
        if not os.path.exists(DATA_FILE):
            return None

        df = pd.read_csv(DATA_FILE)
        product_df = df[df['name'] == product_name]

        if len(product_df) < 2:
            return None

        # Second last record
        return float(product_df['price'].iloc[-2])

    except Exception as e:
        logger.error(f"Error getting previous price: {e}")
        return None
