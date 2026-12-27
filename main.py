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
    pygame:     game graphics, rendering, and native stock charts
        Price simulation: Stock.update_price combines a random Gaussian price change with a trend, 
                          then rounds the price and prevents it from dropping below $0.01.

        Portfolio calculations: Portfolio uses multiplication and addition for trades and holdings value.

        Chart calculations: GraphRenderer.render_stock_chart maps prices to pixel coordinates and calculates 
                            the 20-point moving average with sum(...)/20.

        Drawing: GraphRenderer uses Pygame lines, polygons, circles, rectangles, fonts, and surfaces to draw the chart.

Pyinstaller command to build the exe: 
    python -m PyInstaller --clean --noconfirm --onefile --windowed --name StonkTrader --add-data "click3.wav;." --add-data "BossMain.wav;." main.py    

To Do: 
    Change up the colors by following a pallete
    Change up the actual UX because it is awful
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
    design that I worked on recently aquired like 25,000 dollars off a grant from the Aletheia Climate Prize.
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
        self.title_font = pygame.font.Font(None, max(1, round(26 * self.scale)))
        self.label_font = pygame.font.Font(None, max(1, round(22 * self.scale)))
        self.small_font = pygame.font.Font(None, max(1, round(18 * self.scale)))

    def render_stock_chart(self, stock):
        self.surface.fill(WHITE)

        if len(stock.price_history) < 2:
            text = self.label_font.render('Insufficient data', True, DARK_GRAY)
            self.surface.blit(text, text.get_rect(center=(self.width // 2, self.height // 2)))
            return self.surface

        left, right, top, bottom = (
            round(65 * self.scale),
            round(20 * self.scale),
            round(45 * self.scale),
            round(45 * self.scale),
        )
        plot_left = left
        plot_right = self.width - right
        plot_top = top
        plot_bottom = self.height - bottom
        plot_width = plot_right - plot_left
        plot_height = plot_bottom - plot_top

        title = self.title_font.render(f'{stock.symbol} - {stock.name}', True, BLACK)
        title_x = (self.width - title.get_width()) // 2
        self.surface.blit(title, (title_x, round(8 * self.scale)))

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
                self.surface, (220, 220, 220), (plot_left, int(y)), (plot_right, int(y)),
                max(1, round(self.scale)),
            )
            value = max_price - (i / 5) * price_range
            label = self.small_font.render(f'${value:.2f}', True, DARK_GRAY)
            self.surface.blit(label, (plot_left - label.get_width() - round(5 * self.scale), int(y) - label.get_height() // 2))

        if len(stock.timestamps) == len(prices):
            for i in range(6):
                index = round(i / 5 * (len(prices) - 1))
                x = plot_left + (i / 5) * plot_width
                label = self.small_font.render(stock.timestamps[index].strftime('%H:%M:%S'), True, DARK_GRAY)
                self.surface.blit(label, (int(x) - label.get_width() // 2, plot_bottom + round(8 * self.scale)))

        line_points = [point(i, price) for i, price in enumerate(prices)]
        fill_points = [(plot_left, plot_bottom), *line_points, (plot_right, plot_bottom)]
        area = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.polygon(area, (173, 216, 230, 95), fill_points)
        self.surface.blit(area, (0, 0))
        axis_width = max(1, round(self.scale))
        pygame.draw.line(self.surface, BLACK, (plot_left, plot_top), (plot_left, plot_bottom), axis_width)
        pygame.draw.line(self.surface, BLACK, (plot_left, plot_bottom), (plot_right, plot_bottom), axis_width)
        if len(line_points) > 1:
            pygame.draw.lines(self.surface, BLUE, False, line_points, max(1, round(2 * self.scale)))

        if len(prices) >= 20:
            ma_points = []
            for i in range(19, len(prices)):
                average = sum(prices[i - 19:i + 1]) / 20
                ma_points.append(point(i, average))
            if len(ma_points) > 1:
                pygame.draw.lines(self.surface, RED, False, ma_points, max(1, round(2 * self.scale)))

        if len(prices) > 1:
            change = prices[-1] - prices[-2]
            change_percent = (change / prices[-2]) * 100 if prices[-2] else 0
            change_text = f'Change: {change:+.2f} ({change_percent:+.1f}%)'
            change_color = (0, 160, 0) if change >= 0 else RED
            text = self.small_font.render(change_text, True, change_color)
            text_rect = text.get_rect(topleft=(plot_left + round(8 * self.scale), plot_top + round(8 * self.scale)))
            background = text_rect.inflate(round(8 * self.scale), round(6 * self.scale))
            pygame.draw.rect(self.surface, WHITE, background)
            pygame.draw.rect(self.surface, LIGHT_GRAY, background, 1)
            self.surface.blit(text, text_rect)

        legend_y = plot_top + round(8 * self.scale)
        pygame.draw.line(
            self.surface, BLUE,
            (plot_right - round(130 * self.scale), legend_y),
            (plot_right - round(110 * self.scale), legend_y),
            max(1, round(2 * self.scale)),
        )
        price_label = self.small_font.render('Price', True, BLACK)
        self.surface.blit(price_label, (plot_right - round(104 * self.scale), legend_y - round(8 * self.scale)))
        if len(prices) >= 20:
            pygame.draw.line(
                self.surface, RED,
                (plot_right - round(65 * self.scale), legend_y),
                (plot_right - round(45 * self.scale), legend_y),
                max(1, round(2 * self.scale)),
            )
            ma_label = self.small_font.render('MA', True, BLACK)
            self.surface.blit(ma_label, (plot_right - round(39 * self.scale), legend_y - round(8 * self.scale)))

        current_point = point(len(prices) - 1, prices[-1])
        radius = max(1, round(5 * self.scale))
        pygame.draw.circle(self.surface, YELLOW, current_point, radius)
        pygame.draw.circle(self.surface, BLUE, current_point, radius, max(1, round(2 * self.scale)))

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
        self.graph_renderer = GraphRenderer(
            max(1, round(700 * self.scale_x)),
            max(1, round(400 * self.scale_y)),
        )
        self.graph_surface = None
        
        # UI elements
        self.buttons = {
            'buy': self.scaled_rect((50, 750, 80, 40)),
            'sell': self.scaled_rect((140, 750, 80, 40)),
        }
        
        self.quantity_input_rect = self.scaled_rect((50, 800, 200, 30))
        
        # Graph area
        self.graph_area = self.scaled_rect((450, 50, 700, 400))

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

    def draw_rect(self, color, rect, width=0, border_radius=0):
        pygame.draw.rect(
            self.screen,
            color,
            self.scaled_rect(rect),
            round(width * self.ui_scale),
            border_radius=round(border_radius * self.ui_scale),
        )

    def draw_stock_list(self):
        # Stock list background
        self.draw_rect(LIGHT_GRAY, (20, 50, 400, 650))
        self.draw_rect(BLACK, (20, 50, 400, 650), 2)
        
        title = self.large_font.render("STOCK MARKET", True, BLACK)
        self.blit(title, (30, 60))
        
        # Column headers
        headers = ["Symbol", "Price", "Change", "Holdings"]
        header_x = [30, 140, 250, 330]
        for i, header in enumerate(headers):
            text = self.font.render(header, True, BLACK)
            self.blit(text, (header_x[i], 100))
        
        # Stock entries
        for i, stock in enumerate(self.stocks):
            y = 130 + i * 65
            
            # Highlight selected stock
            if i == self.selected_stock:
                self.draw_rect(YELLOW, (25, y-5, 390, 60))
            
            # Stock symbol
            symbol_text = self.font.render(stock.symbol, True, BLACK)
            self.blit(symbol_text, (30, y))
            
            # Stock name
            name_text = self.small_font.render(stock.name[:20], True, DARK_GRAY)
            self.blit(name_text, (30, y + 25))
            
            # Current price
            price_text = self.font.render(f"${stock.price:.2f}", True, BLACK)
            self.blit(price_text, (140, y))
            
            # Price change
            if len(stock.price_history) > 1:
                change = stock.price - stock.price_history[-2]
                change_percent = (change / stock.price_history[-2]) * 100
                change_color = GREEN if change >= 0 else RED
                change_text = f"{change:+.2f}"
                change_percent_text = f"({change_percent:+.1f}%)"
                
                change_surface = self.small_font.render(change_text, True, change_color)
                self.blit(change_surface, (250, y + 5))
                
                percent_surface = self.small_font.render(change_percent_text, True, change_color)
                self.blit(percent_surface, (250, y + 20))
            
            # Holdings
            holdings = self.portfolio.holdings.get(stock.symbol, 0)
            if holdings > 0:
                holdings_text = self.font.render(str(holdings), True, BLUE)
                self.blit(holdings_text, (330, y))
                
                # Holdings value
                value = holdings * stock.price
                value_text = self.small_font.render(f"${value:.0f}", True, BLUE)
                self.blit(value_text, (330, y + 20))
    
    def draw_graph(self):
        stock = self.stocks[self.selected_stock]
        self.graph_surface = self.graph_renderer.render_stock_chart(stock)
        self.screen.blit(self.graph_surface, (self.graph_area.x, self.graph_area.y))
        pygame.draw.rect(self.screen, BLACK, self.graph_area, max(1, round(2 * self.ui_scale)))    # Draw graph border
    
    def draw_portfolio_info(self):
        # Portfolio background
        self.draw_rect(LIGHT_GRAY, (450, 480, 700, 180))
        self.draw_rect(BLACK, (450, 480, 700, 180), 2)
        
        # Portfolio title
        title = self.large_font.render("PORTFOLIO SUMMARY", True, BLACK)
        self.blit(title, (460, 490))
        
        # Cash
        cash_text = self.font.render(f"Cash Available: ${self.portfolio.cash:,.2f}", True, BLACK)
        self.blit(cash_text, (460, 530))
        
        # Total portfolio value
        total_value = self.portfolio.get_portfolio_value(self.stocks)
        total_text = self.font.render(f"Total Portfolio Value: ${total_value:,.2f}", True, BLACK)
        self.blit(total_text, (460, 560))
        
        # Profit/Loss
        profit_loss = total_value - INITIAL_CASH 
        profit_color = GREEN if profit_loss >= 0 else RED
        profit_text = self.font.render(f"Profit/Loss: ${profit_loss:+,.2f}", True, profit_color)
        self.blit(profit_text, (460, 590))
        
        # Return percentage
        return_percent = (profit_loss / INITIAL_CASH) * 100
        return_text = self.font.render(f"Return: {return_percent:+.1f}%", True, profit_color)
        self.blit(return_text, (460, 620))
        
        # Holdings summary
        holdings_x = 750
        holdings_y = 530
        holdings_title = self.font.render("Current Holdings:", True, BLACK)
        self.blit(holdings_title, (holdings_x, 500))
        
        if not self.portfolio.holdings:
            no_holdings_text = self.small_font.render("No holdings", True, GRAY)
            self.blit(no_holdings_text, (holdings_x, holdings_y))
        else:
            row = 0
            for symbol, quantity in self.portfolio.holdings.items():
                if row >= 5:  # Limit display to 5 rows
                    break
                for stock in self.stocks:
                    if stock.symbol == symbol:
                        value = quantity * stock.price
                        holding_text = f"{symbol}: {quantity} shares"
                        value_text = f"Value: ${value:,.0f}"
                        
                        holding_surface = self.small_font.render(holding_text, True, BLACK)
                        value_surface = self.small_font.render(value_text, True, BLUE)
                        
                        self.blit(holding_surface, (holdings_x, holdings_y + row * 25))
                        self.blit(value_surface, (holdings_x, holdings_y + row * 25 + 12))
                        break
                row += 1
    
    def draw_trading_interface(self):
        # Trading interface background
        self.draw_rect(LIGHT_GRAY, (20, 720, 400, 150))
        self.draw_rect(BLACK, (20, 720, 400, 150), 2)
        
        # Selected stock info
        stock = self.stocks[self.selected_stock]
        stock_info = f"Trading: {stock.symbol} @ ${stock.price:.2f}"
        info_surface = self.font.render(stock_info, True, BLACK)
        self.blit(info_surface, (30, 730))
        
        # Transaction cost calculation
        if self.quantity_input and self.quantity_input.isdigit():
            quantity = int(self.quantity_input)
            cost = quantity * stock.price
            cost_text = f"Total Cost: ${cost:,.2f}"
            cost_surface = self.small_font.render(cost_text, True, BLACK)
            self.blit(cost_surface, (250, 730))
        
        # Buttons
        for button_name, rect in self.buttons.items():
            color = GRAY
            if button_name == self.transaction_mode.lower():
                color = GREEN if button_name == 'buy' else RED
            
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, BLACK, rect, max(1, round(2 * self.ui_scale)))
            
            text = self.font.render(button_name.upper(), True, BLACK)
            text_rect = text.get_rect(center=rect.center)
            self.screen.blit(text, text_rect)
        
        # Quantity input
        input_color = WHITE if self.input_active else LIGHT_GRAY
        pygame.draw.rect(self.screen, input_color, self.quantity_input_rect)
        pygame.draw.rect(self.screen, BLACK, self.quantity_input_rect, max(1, round(2 * self.ui_scale)))
        
        # Input text
        input_text = self.font.render(self.quantity_input, True, BLACK)
        self.screen.blit(input_text, (self.quantity_input_rect.x + round(5 * self.scale_x), self.quantity_input_rect.y + round(5 * self.scale_y)))
        
        # Cursor
        if self.input_active:
            cursor_x = self.quantity_input_rect.x + round(5 * self.scale_x) + input_text.get_width()
            pygame.draw.line(self.screen, BLACK, 
                           (cursor_x, self.quantity_input_rect.y + round(5 * self.scale_y)),
                           (cursor_x, self.quantity_input_rect.y + round(20 * self.scale_y)),
                           max(1, round(2 * self.ui_scale)))

    def set_message(self, text, color=BLACK):
        self.message = text
        self.message_color = color
        self.message_timer = time.time() + self.MESSAGE_DURATION

    def display_message(self):
        if self.message and time.time() < self.message_timer:
            message_surface = self.large_font.render(self.message, True, self.message_color)
            message_rect = message_surface.get_rect(
                center=(self.screen.get_width() // 2, self.screen.get_height() - round(50 * self.scale_y))
            )
            # Add a background rectangle for better visibility
            bg_rect = message_rect.inflate(round(20 * self.scale_x), round(10 * self.scale_y))
            pygame.draw.rect(self.screen, LIGHT_GRAY, bg_rect, border_radius=round(5 * self.ui_scale))
            pygame.draw.rect(self.screen, BLACK, bg_rect, max(1, round(2 * self.ui_scale)), border_radius=round(5 * self.ui_scale))
            self.screen.blit(message_surface, message_rect)
        else:
            self.message = "" # Clear message if time is up
            self.message_timer = 0
    
    def handle_click(self, pos):
        # Check stock selection
        for i in range(len(self.stocks)):
            stock_rect = self.scaled_rect((25, 125 + i * 65, 390, 60))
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
        
        # Check quantity input
        if self.quantity_input_rect.collidepoint(pos):
            self.sounds['click'].play()
            self.input_active = True
            self.set_message("Enter quantity", BLACK)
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
            self.screen.fill(WHITE)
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