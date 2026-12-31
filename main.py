import asyncio
import pygame
import random
import math
import time
from datetime import datetime, timedelta
import json
import os

""" Stock Market Simulator 
Author: Yazdan Ali Khan
Link to GitHub Repository: https://github.com/Yhoqw/Stonks_trader
Link to itch.io page: https://cluster.itch.io/stonk-trader
Size: 30.3 MB

This is a stock market simulator game that allows users to trade stocks in real-time.
The technology used for this game is the Python game engine with libraries such 

Pyinstaller command to build the exe:     
    
    python -m PyInstaller --clean --noconfirm --onefile --windowed --name StonkTrader --add-data "click3.wav;." --add-data "BossMain.wav;." main.py

    --clean: clears PyInstaller’s cached build files before building.
    --noconfirm: overwrites existing output without asking.
    --onefile: packages the app into a single EXE. It extracts its contents when launched, so startup can take a little longer.
    --windowed: doesn’t open a console window alongside the game.
    --name StonkTrader: names the EXE StonkTrader.exe.
    --icon "Stonks.ico": sets the Windows EXE’s icon.
    --add-data "source;destination": bundles a non-code file. The semicolon is PyInstaller’s Windows separator.
    main.py: the script PyInstaller packages.

To Do: 
    that includes like text sizes and box placements
    Change up the graph because no labels, the key is not great, no grids, the colors are off

    although this version was better than the Godot version this was also awful and the best version of this game might have 
    been built in construct freaking 2. Also as far AI coding assistants go Copilot might just be the worst, ChatGPT generates
    some god awful boiler plate code but thats why I know not to ever actually use it for game dev. I think opencode has been my
    go to with some consultation with claude. I used Warp for a second there and I liked it when it didnt run out of tokens. Yeah
    now I remember I used the gemini CLI tool quite often and it wasnt bad. BTW I have a machines exam tommorow which I should 
    study for but now I fell into a rabbit hole of fixing one of my old projects. I think I made this in the summer of my first
    year. Uni really went to shi@ man! My roommate just told me he dreamt of my father catching him on instagram. If you read this
    comment, if anyone at all just like give a comment on the game itch page that you read this rambling or offer me a job both
    works, Ive got experience in embedded systemsm, buisness management software engineering and robotics. A flood detection system
    design that I worked on recently acquired like 25,000 dollars off a grant from the Aletheia Climate Prize.

    Asked Claude for some references to other stock trading games and further research
    Link to Claude chat: https://claude.ai/share/83cb35e9-30e5-40a0-8701-391c8ca8bd3f

    STONKS-9800: retro terminal, CRT filter, kind of finance bro simulator, gambling mini games
    Wall Street Raider: Hard Core Wall street trading simulator 
    Space Warlord Organ Trading Simulator: Not remotely similar in premise but its probably the most popular
"""

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 900
FPS = 60
INITIAL_CASH = 10000
MAX_WINDOW_SCALE = 0.8
WINDOW_MARGIN = 80

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0) 
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)

# Dashboard palette
BACKGROUND = (15, 27, 47)
PANEL = (28, 45, 73)
PANEL_SELECTED = (52, 73, 110)
TEXT = (239, 244, 252)
MUTED_TEXT = (151, 167, 191)
BORDER = (41, 59, 88)
ACCENT = (255, 195, 77)
POSITIVE = (99, 194, 249)
NEGATIVE = (255, 137, 96)
GRID = (45, 64, 94)

# Dashboard layout uses the 1400x900 logical coordinate space.
MARKET_PANEL = (20, 90, 360, 790)
CHART_PANEL = (397, 90, 650, 552)
TRADE_PANEL = (1060, 90, 320, 552)
HOLDINGS_PANEL = (397, 656, 983, 212)
MARKET_ROW = (28, 151, 344, 78)
MARKET_ROW_SPACING = 84
BUY_BUTTON = (1085, 150, 135, 50)
SELL_BUTTON = (1232, 150, 130, 50)
QUANTITY_FIELD = (1085, 250, 277, 52)
TRADE_BUTTON = (1085, 435, 277, 60)

class Stock:
    """Generic class used for all stocks in the game
    Params:
        symbol (str): The stock's symbol
        name (str): The stock's name
        initial_price (float): The stock's initial price

    Attributes:
        symbol (str): The stock's symbol
        name (str): The stock's name
        price (float): The stock's current price
        price_history (list): A list of the stock's historical prices
        timestamps (list): A list of timestamps corresponding to the price history
        last_update (float): The time of the last price update
        volatility (float): The stock's volatility, affecting how much the price can change
        trend (int): The stock's trend, affecting whether the price is more likely to go up or down
        trend_strength (float): The strength of the trend, affecting how much the trend influences the price
    
    Methods:
        update_price(): Updates the stock's price based on its volatility and trend
    """
    def __init__(self, symbol, name, initial_price):
        self.symbol = symbol
        self.name = name
        self.price = initial_price
        self.price_history = [initial_price]
        self.timestamps = [datetime.now()]
        self.last_update = time.time()
        self.volatility = random.uniform(0.5, 2.0)
        self.trend = random.choice([-1, 0, 1])
        self.trend_strength = random.uniform(0.1, 0.3)
        
    def update_price(self):
        current_time = time.time()
        if current_time - self.last_update >= 1.0:  # Update every second
            # Random walk with trend
            change_percent = random.gauss(0, self.volatility / 100)
            trend_influence = self.trend * self.trend_strength / 100
            change_percent += trend_influence
            
            new_price = self.price * (1 + change_percent)
            new_price = max(0.01, new_price)  # Prevent negative prices
            
            self.price = round(new_price, 2)
            self.price_history.append(self.price)
            self.timestamps.append(datetime.now())
            
            # Keep only last 300 price points for performance
            if len(self.price_history) > 300:
                self.price_history.pop(0)
                self.timestamps.pop(0)
            
            # Occasionally change trend
            if random.random() < 0.05:  # 5% chance per update
                self.trend = random.choice([-1, 0, 1])
                self.trend_strength = random.uniform(0.1, 0.3)
            
            self.last_update = current_time

class Portfolio:
    """Class representing the player's portfolio, including cash and stock holdings.
    
    Params:
        initial_cash (float): The initial amount of cash in the portfolio.
    """
    def __init__(self, initial_cash=INITIAL_CASH):
        self.cash = initial_cash
        self.holdings = {}  # {symbol: quantity}
        self.transaction_history = []
        
    def buy_stock(self, stock, quantity):
        total_cost = stock.price * quantity
        if self.cash >= total_cost:
            self.cash -= total_cost
            if stock.symbol in self.holdings:
                self.holdings[stock.symbol] += quantity
            else:
                self.holdings[stock.symbol] = quantity
            
            self.transaction_history.append({
                'type': 'BUY',
                'symbol': stock.symbol,
                'quantity': quantity,
                'price': stock.price,
                'timestamp': datetime.now()
            })
            return True
        return False
    
    def sell_stock(self, stock, quantity):
        if stock.symbol in self.holdings and self.holdings[stock.symbol] >= quantity:
            self.cash += stock.price * quantity
            self.holdings[stock.symbol] -= quantity
            
            if self.holdings[stock.symbol] == 0:
                del self.holdings[stock.symbol]
            
            self.transaction_history.append({
                'type': 'SELL',
                'symbol': stock.symbol,
                'quantity': quantity,
                'price': stock.price,
                'timestamp': datetime.now()
            })
            return True
        return False
    
    def get_portfolio_value(self, stocks):
        total_value = self.cash
        for symbol, quantity in self.holdings.items():
            for stock in stocks:
                if stock.symbol == symbol:
                    total_value += stock.price * quantity
                    break
        return total_value

class GraphRenderer:
    def __init__(self, width=700, height=400):
        self.width = width
        self.height = height
        self.scale = min(width / 700, height / 400)
        self.surface = pygame.Surface((width, height), pygame.SRCALPHA)
        self.label_font = pygame.font.Font(None, max(1, round(22 * self.scale)))
        self.small_font = pygame.font.Font(None, max(1, round(18 * self.scale)))

    def render_stock_chart(self, stock):
        self.surface.fill(PANEL)

        if len(stock.price_history) < 2:
            text = self.label_font.render('Collecting price history...', True, MUTED_TEXT)
            self.surface.blit(text, text.get_rect(center=(self.width // 2, self.height // 2)))
            return self.surface

        left, right, top, bottom = (
            round(80 * self.scale),
            round(24 * self.scale),
            round(155 * self.scale),
            round(42 * self.scale),
        )
        plot_left = left
        plot_right = self.width - right
        plot_top = top
        plot_bottom = self.height - bottom
        plot_width = plot_right - plot_left
        plot_height = plot_bottom - plot_top

        prices = stock.price_history
        min_price = min(prices)
        max_price = max(prices)
        padding = max((max_price - min_price) * 0.08, max_price * 0.01, 0.01)
        min_price -= padding
        max_price += padding
        price_range = max(max_price - min_price, 0.01)

        def point(index, price):
            x = plot_left + (index / max(len(prices) - 1, 1)) * plot_width
            y = plot_bottom - ((price - min_price) / price_range) * plot_height
            return int(x), int(y)

        for i in range(6):
            y = plot_top + (i / 5) * plot_height
            pygame.draw.line(
                self.surface, GRID, (plot_left, int(y)), (plot_right, int(y)),
                max(1, round(self.scale)),
            )
            value = max_price - (i / 5) * price_range
            label = self.small_font.render(f'${value:.2f}', True, MUTED_TEXT)
            self.surface.blit(label, (plot_left - label.get_width() - round(5 * self.scale), int(y) - label.get_height() // 2))

        if len(stock.timestamps) == len(prices):
            for i in range(6):
                index = round(i / 5 * (len(prices) - 1))
                x = plot_left + (i / 5) * plot_width
                label = self.small_font.render(stock.timestamps[index].strftime('%H:%M:%S'), True, MUTED_TEXT)
                self.surface.blit(label, (int(x) - label.get_width() // 2, plot_bottom + round(8 * self.scale)))

        line_points = [point(i, price) for i, price in enumerate(prices)]
        fill_points = [(plot_left, plot_bottom), *line_points, (plot_right, plot_bottom)]
        area = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.polygon(area, (*POSITIVE, 28), fill_points)
        self.surface.blit(area, (0, 0))
        axis_width = max(1, round(self.scale))
        pygame.draw.line(self.surface, BORDER, (plot_left, plot_top), (plot_left, plot_bottom), axis_width)
        pygame.draw.line(self.surface, BORDER, (plot_left, plot_bottom), (plot_right, plot_bottom), axis_width)
        if len(line_points) > 1:
            pygame.draw.lines(self.surface, POSITIVE, False, line_points, max(1, round(2 * self.scale)))

        if len(prices) >= 20:
            ma_points = []
            for i in range(19, len(prices)):
                average = sum(prices[i - 19:i + 1]) / 20
                ma_points.append(point(i, average))
            if len(ma_points) > 1:
                pygame.draw.lines(self.surface, ACCENT, False, ma_points, max(1, round(2 * self.scale)))

        legend_y = plot_top + round(8 * self.scale)
        pygame.draw.line(
            self.surface, POSITIVE,
            (plot_right - round(130 * self.scale), legend_y),
            (plot_right - round(110 * self.scale), legend_y),
            max(1, round(2 * self.scale)),
        )
        price_label = self.small_font.render('Price', True, MUTED_TEXT)
        self.surface.blit(price_label, (plot_right - round(104 * self.scale), legend_y - round(8 * self.scale)))
        if len(prices) >= 20:
            pygame.draw.line(
                self.surface, ACCENT,
                (plot_right - round(65 * self.scale), legend_y),
                (plot_right - round(45 * self.scale), legend_y),
                max(1, round(2 * self.scale)),
            )
            ma_label = self.small_font.render('MA', True, MUTED_TEXT)
            self.surface.blit(ma_label, (plot_right - round(39 * self.scale), legend_y - round(8 * self.scale)))

        current_point = point(len(prices) - 1, prices[-1])
        radius = max(1, round(5 * self.scale))
        pygame.draw.circle(self.surface, ACCENT, current_point, radius)
        pygame.draw.circle(self.surface, POSITIVE, current_point, radius, max(1, round(2 * self.scale)))

        return self.surface

class StockTradingGame:
    def __init__(self):
        display_info = pygame.display.Info()
        available_width = max(1, display_info.current_w - WINDOW_MARGIN)
        available_height = max(1, display_info.current_h - WINDOW_MARGIN)
        window_scale = min(
            MAX_WINDOW_SCALE,
            available_width / SCREEN_WIDTH,
            available_height / SCREEN_HEIGHT,
        )
        window_size = (
            int(SCREEN_WIDTH * window_scale),
            int(SCREEN_HEIGHT * window_scale),
        )
        self.screen = pygame.display.set_mode(window_size)
        self.scale_x = window_size[0] / SCREEN_WIDTH
        self.scale_y = window_size[1] / SCREEN_HEIGHT
        self.ui_scale = min(self.scale_x, self.scale_y)
        asset_dir = os.path.dirname(os.path.abspath(__file__))
        icon = pygame.image.load(os.path.join(asset_dir, 'Stonks.png'))
        pygame.display.set_icon(pygame.transform.scale(icon, (32, 32)))
        pygame.display.set_caption("STONKS TRADER")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, max(1, round(24 * self.ui_scale)))
        self.small_font = pygame.font.Font(None, max(1, round(18 * self.ui_scale)))
        self.large_font = pygame.font.Font(None, max(1, round(32 * self.ui_scale)))
        self.price_font = pygame.font.Font(None, max(1, round(42 * self.ui_scale)))
        
        # Initialize sound
        pygame.mixer.init()
        try:
            self.sounds = {
                'click': pygame.mixer.Sound(os.path.join(asset_dir, 'click3.wav'))
            }
        except (pygame.error, FileNotFoundError) as e:
            print(f"Couldn't load sound files: {e}. Game will run without sound.")
            # Create a dummy sound class that does nothing so the game doesn't crash
            class DummySound:
                def play(self): pass
            self.sounds = {key: DummySound() for key in ['click']}
        
        #Background Music
        try:
            pygame.mixer.music.load(os.path.join(asset_dir, 'BossMain.wav'))
            pygame.mixer.music.set_volume(0.4) # Adjust volume (0.0 to 1.0)
            pygame.mixer.music.play(loops=-1) # Loop indefinitely
        except (pygame.error, FileNotFoundError) as e:
            print(f"Couldn't load background music 'BossMain.wav': {e}")

        # Initialize stocks
        self.stocks = [
            Stock("AAPL", "Apple Inc.", 150.00),
            Stock("GOOGL", "Alphabet Inc.", 2500.00),
            Stock("MSFT", "Microsoft Corp.", 300.00),
            Stock("TSLA", "Tesla Inc.", 800.00),
            Stock("AMZN", "Amazon.com Inc.", 3200.00),
            Stock("META", "Meta Platforms", 320.00),
            Stock("NVDA", "NVIDIA Corp.", 450.00),
            Stock("NFLX", "Netflix Inc.", 400.00)
        ]
        
        self.portfolio = Portfolio()
        self.selected_stock = 0
        self.quantity_input = ""
        self.input_active = False
        self.transaction_mode = "BUY"  # BUY or SELL
        
        # Graph renderer
        self.graph_area = self.scaled_rect(CHART_PANEL)
        self.graph_renderer = GraphRenderer(*self.graph_area.size)
        self.graph_surface = None
        
        # UI elements
        self.buttons = {
            'buy': self.scaled_rect(BUY_BUTTON),
            'sell': self.scaled_rect(SELL_BUTTON),
        }
        
        self.quantity_input_rect = self.scaled_rect(QUANTITY_FIELD)
        self.trade_button_rect = self.scaled_rect(TRADE_BUTTON)
        
        # Message system
        self.message = ""
        self.message_timer = 0
        self.MESSAGE_DURATION = 3 # seconds

    def scaled_point(self, point):
        return round(point[0] * self.scale_x), round(point[1] * self.scale_y)

    def scaled_rect(self, rect):
        x, y, width, height = rect
        left, top = self.scaled_point((x, y))
        right, bottom = self.scaled_point((x + width, y + height))
        return pygame.Rect(left, top, right - left, bottom - top)

    def blit(self, surface, position):
        self.screen.blit(surface, self.scaled_point(position))

    def draw_text(self, text, position, font=None, color=TEXT, align="topleft"):
        surface = (font or self.font).render(str(text), True, color)
        rect = surface.get_rect()
        setattr(rect, align, self.scaled_point(position))
        self.screen.blit(surface, rect)
        return rect

    def draw_rect(self, color, rect, width=0, border_radius=0):
        pygame.draw.rect(
            self.screen,
            color,
            self.scaled_rect(rect),
            round(width * self.ui_scale),
            border_radius=round(border_radius * self.ui_scale),
        )

    def draw_card(self, rect, color=PANEL):
        self.draw_rect(color, rect, border_radius=14)
        self.draw_rect(BORDER, rect, width=1, border_radius=14)

    def draw_stock_list(self):
        self.draw_card(MARKET_PANEL)
        panel_x, panel_y, _, _ = MARKET_PANEL
        self.draw_text("Market", (panel_x + 20, panel_y + 22), self.large_font)

        row_x, first_row_y, row_width, row_height = MARKET_ROW
        for index, stock in enumerate(self.stocks):
            row_y = first_row_y + index * MARKET_ROW_SPACING
            row = (row_x, row_y, row_width, row_height)
            selected = index == self.selected_stock
            if selected:
                self.draw_rect(PANEL_SELECTED, row, border_radius=8)
                self.draw_rect(ACCENT, (row_x, row_y, 4, row_height), border_radius=2)

            previous = stock.price_history[-2] if len(stock.price_history) > 1 else stock.price
            change_percent = ((stock.price - previous) / previous * 100) if previous else 0
            change_color = POSITIVE if change_percent >= 0 else NEGATIVE
            direction = "+" if change_percent >= 0 else "-"
            change_text = f"{direction} {abs(change_percent):.1f}%"

            self.draw_text(
                stock.symbol,
                (row_x + 16, row_y + row_height // 2),
                self.font,
                TEXT,
                align="midleft",
            )
            self.draw_text(
                f"${stock.price:,.2f}",
                (row_x + 176, row_y + row_height // 2),
                self.font,
                TEXT,
                align="midright",
            )
            self.draw_text(
                change_text,
                (row_x + row_width - 14, row_y + row_height // 2),
                self.small_font,
                change_color,
                align="midright",
            )
    
    def draw_graph(self):
        stock = self.stocks[self.selected_stock]
        self.draw_card(CHART_PANEL)
        self.graph_surface = self.graph_renderer.render_stock_chart(stock)
        self.screen.blit(self.graph_surface, (self.graph_area.x, self.graph_area.y))
        pygame.draw.rect(
            self.screen,
            BORDER,
            self.graph_area,
            max(1, round(self.ui_scale)),
            border_radius=round(14 * self.ui_scale),
        )

        panel_x, panel_y, _, _ = CHART_PANEL
        self.draw_text(
            f"{stock.symbol}, {stock.name}",
            (panel_x + 24, panel_y + 22),
            self.large_font,
        )
        self.draw_text(
            f"${stock.price:,.2f}",
            (panel_x + 24, panel_y + 61),
            self.price_font,
        )

        previous = stock.price_history[-2] if len(stock.price_history) > 1 else stock.price
        change = stock.price - previous
        change_percent = (change / previous * 100) if previous else 0
        change_color = POSITIVE if change >= 0 else NEGATIVE
        direction = "+" if change >= 0 else "-"
        self.draw_text(
            f"{direction} {abs(change):.2f} ({abs(change_percent):.1f}%)",
            (panel_x + 225, panel_y + 82),
            self.font,
            change_color,
            align="midleft",
        )
        self.draw_text(
            "Price",
            (panel_x + CHART_PANEL[2] - 24, panel_y + 36),
            self.small_font,
            MUTED_TEXT,
            align="topright",
        )

    def draw_dashboard_header(self):
        self.draw_text("Stonks Trader", (24, 24), self.large_font, ACCENT)

        total_value = self.portfolio.get_portfolio_value(self.stocks)
        profit_loss = total_value - INITIAL_CASH
        return_percent = profit_loss / INITIAL_CASH * 100
        profit_color = POSITIVE if profit_loss >= 0 else NEGATIVE

        stats = (
            ("Cash", f"${self.portfolio.cash:,.2f}", TEXT),
            ("Portfolio value", f"${total_value:,.2f}", TEXT),
            ("Profit / loss", f"${profit_loss:+,.2f} ({return_percent:+.1f}%)", profit_color),
        )
        for index, (label, value, color) in enumerate(stats):
            x = 720 + index * 235
            self.draw_text(label, (x, 18), self.small_font, MUTED_TEXT)
            self.draw_text(value, (x, 42), self.font, color)
    
    def draw_portfolio_info(self):
        self.draw_card(HOLDINGS_PANEL)
        panel_x, panel_y, panel_width, _ = HOLDINGS_PANEL
        self.draw_text("Your holdings", (panel_x + 24, panel_y + 22), self.large_font)

        if not self.portfolio.holdings:
            self.draw_text(
                "No shares yet. Pick a stock, enter a quantity and buy.",
                (panel_x + 24, panel_y + 82),
                self.small_font,
                MUTED_TEXT,
            )
            return

        stocks_by_symbol = {stock.symbol: stock for stock in self.stocks}
        columns = 4
        column_width = (panel_width - 48) // columns
        for index, (symbol, quantity) in enumerate(self.portfolio.holdings.items()):
            stock = stocks_by_symbol.get(symbol)
            if stock is None:
                continue
            column = index % columns
            row = index // columns
            x = panel_x + 24 + column * column_width
            y = panel_y + 78 + row * 48
            self.draw_text(f"{symbol}  {quantity} shares", (x, y), self.small_font, TEXT)
            self.draw_text(
                f"${quantity * stock.price:,.2f}",
                (x, y + 22),
                self.small_font,
                POSITIVE,
            )
    
    def draw_trading_interface(self):
        self.draw_card(TRADE_PANEL)
        stock = self.stocks[self.selected_stock]
        panel_x, panel_y, _, _ = TRADE_PANEL
        self.draw_text(f"Trade {stock.symbol}", (panel_x + 24, panel_y + 22), self.large_font)

        for button_name, rect in self.buttons.items():
            active = button_name.upper() == self.transaction_mode
            color = ACCENT if active and button_name == "buy" else (
                NEGATIVE if active else PANEL_SELECTED
            )
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, BORDER, rect, max(1, round(self.ui_scale)), border_radius=round(8 * self.ui_scale))

            text_color = BACKGROUND if active else TEXT
            text = self.font.render(button_name.title(), True, text_color)
            text_rect = text.get_rect(center=rect.center)
            self.screen.blit(text, text_rect)

        self.draw_text("Quantity", (panel_x + 24, panel_y + 130), self.small_font, MUTED_TEXT)
        field_color = POSITIVE if self.input_active else BORDER
        pygame.draw.rect(self.screen, BACKGROUND, self.quantity_input_rect, border_radius=round(8 * self.ui_scale))
        pygame.draw.rect(
            self.screen,
            field_color,
            self.quantity_input_rect,
            max(1, round(2 * self.ui_scale)),
            border_radius=round(8 * self.ui_scale),
        )
        input_text = self.font.render(self.quantity_input or "1", True, TEXT if self.quantity_input else MUTED_TEXT)
        self.screen.blit(
            input_text,
            (
                self.quantity_input_rect.x + round(14 * self.scale_x),
                self.quantity_input_rect.y + round(12 * self.scale_y),
            ),
        )

        if self.input_active:
            cursor_x = self.quantity_input_rect.x + round(14 * self.scale_x) + input_text.get_width()
            pygame.draw.line(
                self.screen,
                TEXT,
                (cursor_x, self.quantity_input_rect.y + round(10 * self.scale_y)),
                (cursor_x, self.quantity_input_rect.y + self.quantity_input_rect.height - round(10 * self.scale_y)),
                max(1, round(2 * self.ui_scale)),
            )

        quantity = int(self.quantity_input) if self.quantity_input.isdigit() else 0
        total_cost = quantity * stock.price
        cash_after = (
            self.portfolio.cash - total_cost
            if self.transaction_mode == "BUY"
            else self.portfolio.cash + total_cost
        )
        detail_rows = (
            ("Price per share", f"${stock.price:,.2f}"),
            ("Total cost", f"${total_cost:,.2f}"),
            ("Cash after", f"${cash_after:,.2f}"),
        )
        for index, (label, value) in enumerate(detail_rows):
            y = panel_y + 230 + index * 34
            self.draw_text(label, (panel_x + 24, y), self.small_font, MUTED_TEXT)
            self.draw_text(value, (panel_x + 294, y), self.font, TEXT, align="topright")

        button_color = ACCENT if self.transaction_mode == "BUY" else NEGATIVE
        pygame.draw.rect(self.screen, button_color, self.trade_button_rect, border_radius=round(9 * self.ui_scale))
        pygame.draw.rect(
            self.screen,
            BORDER,
            self.trade_button_rect,
            max(1, round(self.ui_scale)),
            border_radius=round(9 * self.ui_scale),
        )
        action = "Buy" if self.transaction_mode == "BUY" else "Sell"
        button_text = f"{action} {quantity} {stock.symbol}" if quantity else f"{action} {stock.symbol}"
        self.draw_text(
            button_text,
            (TRADE_BUTTON[0] + TRADE_BUTTON[2] // 2, TRADE_BUTTON[1] + TRADE_BUTTON[3] // 2),
            self.font,
            BACKGROUND,
            align="center",
        )
        self.draw_text("or press Enter", (panel_x + 24, panel_y + 430), self.small_font, MUTED_TEXT)

    def set_message(self, text, color=TEXT):
        self.message = text
        self.message_color = color
        self.message_timer = time.time() + self.MESSAGE_DURATION

    def display_message(self):
        if self.message and time.time() < self.message_timer:
            message_surface = self.font.render(self.message, True, self.message_color)
            message_rect = message_surface.get_rect(
                center=self.scaled_point((SCREEN_WIDTH // 2, SCREEN_HEIGHT - 45))
            )
            background = message_rect.inflate(round(24 * self.scale_x), round(14 * self.scale_y))
            pygame.draw.rect(self.screen, PANEL_SELECTED, background, border_radius=round(8 * self.ui_scale))
            pygame.draw.rect(
                self.screen,
                BORDER,
                background,
                max(1, round(self.ui_scale)),
                border_radius=round(8 * self.ui_scale),
            )
            self.screen.blit(message_surface, message_rect)
        else:
            self.message = "" # Clear message if time is up
            self.message_timer = 0
    
    def handle_click(self, pos):
        # Check stock selection
        for i in range(len(self.stocks)):
            row_x, row_y, row_width, row_height = MARKET_ROW
            stock_rect = self.scaled_rect(
                (row_x, row_y + i * MARKET_ROW_SPACING, row_width, row_height)
            )
            if stock_rect.collidepoint(pos):
                if self.selected_stock != i:
                    self.sounds['click'].play()
                    self.selected_stock = i
                    # Force graph update when stock changes
                    self.graph_surface = None
                    self.set_message(f"Selected {self.stocks[self.selected_stock].symbol}", BLUE)
                return
        
        # Check button clicks
        for button_name, rect in self.buttons.items():
            if rect.collidepoint(pos):
                self.sounds['click'].play()
                if button_name == 'buy':
                    self.transaction_mode = 'BUY'
                    self.set_message("Ready to BUY", GREEN)
                elif button_name == 'sell':
                    self.transaction_mode = 'SELL'
                    self.set_message("Ready to SELL", RED)
                return

        if self.trade_button_rect.collidepoint(pos):
            self.sounds['click'].play()
            self.execute_transaction()
            return
        
        # Check quantity input
        if self.quantity_input_rect.collidepoint(pos):
            self.sounds['click'].play()
            self.input_active = True
            self.set_message("Enter quantity", TEXT)
        else:
            self.input_active = False
    
    def execute_transaction(self):
        if not self.quantity_input:
            self.set_message("Please enter a quantity.", RED)
            return
        
        if not self.quantity_input.isdigit():
            self.set_message("Invalid quantity. Enter numbers only.", RED)
            self.quantity_input = "" # Clear invalid input
            return
        
        quantity = int(self.quantity_input)
        if quantity <= 0:
            self.set_message("Quantity must be greater than 0.", RED)
            self.quantity_input = "" # Clear invalid input
            return
            
        stock = self.stocks[self.selected_stock]
        
        if self.transaction_mode == 'BUY':
            if self.portfolio.buy_stock(stock, quantity):
                self.set_message(f"BOUGHT {quantity} shares of {stock.symbol} for ${stock.price * quantity:.2f}", GREEN)
                self.sounds['click'].play()
                self.quantity_input = ""
            else:
                self.set_message(f"BUY FAILED: Not enough cash for {quantity} shares of {stock.symbol}", RED)
        elif self.transaction_mode == 'SELL':
            if self.portfolio.sell_stock(stock, quantity):
                self.set_message(f"SOLD {quantity} shares of {stock.symbol} for ${stock.price * quantity:.2f}", BLUE)
                self.sounds['click'].play()
                self.quantity_input = ""
            else:
                current_holdings = self.portfolio.holdings.get(stock.symbol, 0)
                self.set_message(f"SELL FAILED: Not enough {stock.symbol} shares. You have {current_holdings}.", RED)
    
    async def run(self):
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.K_ESCAPE:
                    running = False # Press Escape to exit the program
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        self.handle_click(event.pos)
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False  # Press Escape to exit the program
                    elif self.input_active:
                        if event.key == pygame.K_RETURN:
                            self.execute_transaction()
                        elif event.key == pygame.K_BACKSPACE:
                            self.quantity_input = self.quantity_input[:-1]
                        elif event.unicode.isdigit():
                            self.quantity_input += event.unicode
                    
                    # Stock selection with arrow keys
                    elif event.key == pygame.K_UP:
                        self.selected_stock = (self.selected_stock - 1) % len(self.stocks)
                        self.graph_surface = None  # Force graph update
                        self.set_message(f"Selected {self.stocks[self.selected_stock].symbol}", BLUE)
                        self.sounds['click'].play()
                    elif event.key == pygame.K_DOWN:
                        self.selected_stock = (self.selected_stock + 1) % len(self.stocks)
                        self.graph_surface = None  # Force graph update
                        self.set_message(f"Selected {self.stocks[self.selected_stock].symbol}", BLUE)
                        self.sounds['click'].play()
            
            # Update stock prices
            for stock in self.stocks:
                stock.update_price()
            
            # Draw everything
            self.screen.fill(BACKGROUND)
            self.draw_dashboard_header()
            self.draw_stock_list()
            self.draw_graph()
            self.draw_portfolio_info()
            self.draw_trading_interface()
            self.display_message() # Display messages last so they are on top
            
            pygame.display.flip()
            self.clock.tick(FPS)
            await asyncio.sleep(0)  # Allow browser to handle events
        
        pygame.quit()

if __name__ == "__main__":
    game = StockTradingGame()
    asyncio.run(game.run())