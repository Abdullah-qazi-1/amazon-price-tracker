import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import os
from datetime import datetime
from config import DATA_FILE, GRAPH_FILE
from utils.error_handler import logger


# ============================================
# GRAPH GENERATOR
# Price history ka visual graph banao
# ============================================

def generate_price_graph():
    """
    Saare products ki price history graph mein dikhao
    Portfolio ke liye bohot impressive lagti hai!
    """
    try:
        if not os.path.exists(DATA_FILE):
            logger.warning("No data yet for graph!")
            return False

        df = pd.read_csv(DATA_FILE)
        df['scraped_at'] = pd.to_datetime(df['scraped_at'])

        products = df['name'].unique()

        # Figure size
        fig, axes = plt.subplots(
            len(products), 1,
            figsize=(12, 5 * len(products)),
            facecolor='#1a1a2e'
        )

        # Agar sirf ek product hai
        if len(products) == 1:
            axes = [axes]

        colors = ['#00d4ff', '#ff6b35', '#7bed9f', '#ffa502', '#ff4757']

        for idx, (product_name, ax) in enumerate(zip(products, axes)):
            product_df = df[df['name'] == product_name].copy()
            color = colors[idx % len(colors)]

            # Background
            ax.set_facecolor('#16213e')

            # Price line
            ax.plot(
                product_df['scraped_at'],
                product_df['price'],
                color=color,
                linewidth=2.5,
                marker='o',
                markersize=6,
                label='Price'
            )

            # Area fill
            ax.fill_between(
                product_df['scraped_at'],
                product_df['price'],
                alpha=0.2,
                color=color
            )

            # Min/Max lines
            min_price = product_df['price'].min()
            max_price = product_df['price'].max()

            ax.axhline(y=min_price, color='#7bed9f', linestyle='--',
                      alpha=0.7, label=f'Lowest: ${min_price:.2f}')
            ax.axhline(y=max_price, color='#ff4757', linestyle='--',
                      alpha=0.7, label=f'Highest: ${max_price:.2f}')

            # Labels
            ax.set_title(product_name, color='white', fontsize=14, fontweight='bold', pad=10)
            ax.set_xlabel('Date', color='#aaa', fontsize=10)
            ax.set_ylabel('Price ($)', color='#aaa', fontsize=10)
            ax.tick_params(colors='#aaa')
            ax.legend(facecolor='#0f3460', labelcolor='white', fontsize=9)

            # Grid
            ax.grid(color='#333', linestyle='--', alpha=0.5)
            ax.spines['bottom'].set_color('#333')
            ax.spines['top'].set_color('#333')
            ax.spines['left'].set_color('#333')
            ax.spines['right'].set_color('#333')

            # Date format
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d %H:%M'))
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)

        # Title
        fig.suptitle(
            'Amazon Price Tracker Dashboard',
            color='white',
            fontsize=16,
            fontweight='bold',
            y=1.02
        )

        plt.tight_layout()
        plt.savefig(GRAPH_FILE, dpi=150, bbox_inches='tight',
                   facecolor='#1a1a2e', edgecolor='none')
        plt.close()

        logger.info(f"Graph saved: {GRAPH_FILE}")
        return True

    except Exception as e:
        logger.error(f"Graph generation error: {e}")
        return False
