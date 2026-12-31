# Stonk Trader

Author: Yazdan Ali Khan
Size: 30.3 MB

This is a stock market simulator game that allows users to trade stocks in real-time.
The technology used for this game is the Python game engine with libraries such as pygame

## Thoughts

Although this version was better than the Godot version this was also awful and the best version of this game might have 
been built in Construct freaking 2. Also as far AI coding assistants go Copilot might just be the worst, ChatGPT generates
some god awful boiler plate code but thats why I know not to ever actually use it for game dev. I think opencode has been my
go to with some consultation with claude. I used Warp for a second there and I liked it when it didnt run out of tokens. Yeah
now I remember I used the gemini CLI tool quite often and it wasnt bad. BTW I have a machines exam tommorow which I should 
study for but now I fell into a rabbit hole of fixing one of my old projects. I think I made this in the summer of my first
year. My roommate just told me he dreamt of my father catching him on instagram (low key traumatized). If you read this
comment, if anyone at all just like give a comment on the game's itch page that you have read this or offer me a job both
works, Ive got experience in embedded systemsm, buisness management software engineering and robotics. A flood detection system
design that I worked on recently aquired like 25,000 dollars off a grant from the Aletheia Climate Prize (look i am pitching myself to you!).

## Features

![Stonk Trader gameplay window showing a live stock chart and trading controls](Screenshot%202026-12-31%20175304.png)

- Eight selectable stocks with simulated prices that update once per second.
- A live chart showing price history, a 20-period simple moving average, and the latest price change.
- A simulated portfolio with cash, share holdings, total value, and profit or loss.
- Mouse and keyboard controls, plus sound effects and background music.
- A dark three-panel dashboard with a market watchlist, live chart, trade ticket, and holdings summary.

## How the simulation works

Each stock's percentage price change combines normally distributed random variation with a small trend component:

```text
percentage change = random variation + trend influence
new price = max($0.01, rounded previous price × (1 + percentage change))
```

The trend can change occasionally. Prices are rounded to cents, and each stock retains at most 300 price points.

The chart is drawn directly with Pygame rather than Matplotlib. It maps prices to chart coordinates using the observed minimum and maximum, draws the price line and shaded area, and calculates the 20-point moving average with the arithmetic mean (`sum(window) / 20`). Portfolio value is cash plus the current market value of held shares.

## Requirements and setup

- Python 3.8 or later
- Pygame

Clone the repository, install Pygame, and run the game:

```bash
git clone https://github.com/Yhoqw/Stonks_trader.git
cd Stonks_trader
python -m pip install -r requirements.txt
python main.py
```

The game looks for `click3.wav` and `BossMain.wav` beside `main.py`. If an audio file is unavailable, the game can continue without that sound.

### Build a standalone Windows executable

From the project directory, install the build tool and create the executable:

```bash
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --clean --noconfirm main.spec
```

The resulting `dist/StonkTrader.exe` includes the Pygame runtime and both audio files; it can be run without installing Python or Pygame.

### Build and run in a browser

These are the AIs instructions for me, I don't really know what they say I don't read AI slop, I only write it.

Install Pygbag, build the web package, and serve it over HTTP:

```bash
python -m pip install pygbag
python -m pygbag --build --title "Stonk Trader" --icon Stonks.png .
python -m http.server 8000 --directory build/web
```

Open `http://localhost:8000` in a browser. Serve the generated files over HTTP or HTTPS rather than opening `index.html` directly. The browser build loads its Python/Pygame runtime from the Pygbag CDN, so the browser needs internet access. It may require a click before audio can play, due to browser autoplay restrictions.

## Controls

- Click a stock in the left-hand list, or use the **Up** and **Down** arrow keys to select one.
- Click **BUY** or **SELL** to choose a transaction.
- Click the quantity field, type a whole number of shares, and press **Enter** to trade.
- Press **Esc** to exit.

## Techniques and implementation

- **Price model:** Python's `random.gauss` supplies random variation; an additive trend bias creates a simple random walk with drift. This is for gameplay and is not a financial forecasting model.
- **Moving average:** A simple 20-observation moving average, calculated with Python's built-in `sum`.
- **Chart scaling:** Linear mapping from price and history index to screen coordinates, with padded price bounds.
- **Rendering:** Pygame surfaces, fonts, lines, polygons, circles, and rectangles. Text and chart elements are drawn at the window's rendering resolution.
- **Window sizing:** The game chooses a window size based on desktop dimensions and scales UI coordinates and font sizes to fit.
- **Game loop:** An `asyncio` loop processes Pygame events, updates prices, renders the interface, and yields with `asyncio.sleep(0)`.

## UML Diagrams

### Class Diagram
```mermaid
classDiagram
  class Stock {
    +symbol : str 
    +name : str 
    +price : float 
    +price_history : list 
    +timestamps : list 
    +last_update : list 
    +volatility : float 
    +trend : int
    +trend_strength : float 
    +update_price()
  }
  class Portfolio {
    +cash : float 
    +holdings : dict 
    +transaction_history : list 
    +buy_stock(stock, quantity) bool
    +sell_stock(stock, quantity) bool
    +get_portfolio_value(stocks) float
  }
  class GraphRenderer {
    +width : int 
    +height : int 
    +scale : float 
    +surface : Surface 
    +title_font : Font 
    +label_font : Font 
    +small_font : Font 
    +render_stock_chart(stock) Surface
  }
  class StockTradingGame {
    +screen : Surface 
    +scale : float 
    +clock : Clock 
    +font : Font
    +sounds : dict 
    +stocks : list 
    +portfolio : Portfolio 
    +selected_stock : int
    +quantity_input : str 
    +input_active : bool
    +transaction_mode : str 
    +graph_renderer : GraphRenderer 
    +graph_surface : Surface 
    +buttons : dict 
    +quantity_input_rect : Rect 
    +graph_area : Rect 
    +message : str 
    +message_color : tuple 
    +message_timer : float 
    +MESSAGE_DURATION : int 
    +scaled_point(point)
    +scaled_rect(rect)
    +blit(surface, position)
    +draw_rect(color, rect, width, border_radius)
    +draw_stock_list()
    +draw_graph()
    +draw_portfolio_info()
    +draw_trading_interface()
    +set_message(text, color)
    +display_message()
    +handle_click(pos)
    +execute_transaction()
    +run()
  }
  StockTradingGame *-- "8" Stock
  StockTradingGame *-- "1" Portfolio
  StockTradingGame *-- "1" GraphRenderer
  Portfolio ..> Stock : uses
  GraphRenderer ..> Stock : uses
```

### Sequence Diagram

``` mermaid
sequenceDiagram
  actor Player
  participant G as StockTradingGame
  participant P as Portfolio
  Player->>G: press Enter in quantity box
  G->>G: execute_transaction()
  alt quantity empty or zero
    G->>G: set_message(error)
  else BUY mode
    G->>P: buy_stock(stock, quantity)
    P-->>G: True or False
    G->>G: set_message(result)
  else SELL mode
    G->>P: sell_stock(stock, quantity)
    P-->>G: True or False
    G->>G: set_message(result)
  end
```

### Activity Diagram
``` mermaid
flowchart TD
  S(( )) --> E[Handle events]
  E --> U[Call update_price on each stock]
  U --> D[Draw stock list, graph, portfolio, trading panel, message]
  D --> F[Flip display, tick clock, yield to asyncio]
  F --> R{is running?}
  R -- yes --> E
  R -- no --> Q[pygame.quit]
  Q --> X((( )))
```

## References

These official references document the Python and Pygame APIs used by the project. The simulation formulas and chart calculations are implemented in this project as described above.

- [Python `random` module](https://docs.python.org/3/library/random.html) — Gaussian random values used for price variation.
- [Python `asyncio` tasks](https://docs.python.org/3/library/asyncio-task.html) — asynchronous game loop and cooperative yielding.
- [Pygame display](https://www.pygame.org/docs/ref/display.html) — window creation and display updates.
- [Pygame draw](https://www.pygame.org/docs/ref/draw.html) — chart and interface primitives.
- [Pygame font](https://www.pygame.org/docs/ref/font.html) — rendering labels and interface text.
- [Pygame Surface](https://www.pygame.org/docs/ref/surface.html) — off-screen chart surface and blitting.
- [Pygame event](https://www.pygame.org/docs/ref/event.html) — keyboard and mouse input.
- [Pygame mixer](https://www.pygame.org/docs/ref/mixer.html) — sound effects and background music.
- [Pygbag](https://pygame-web.github.io/) — packaging and running Pygame apps in the browser.

## Project links

- [Source repository](https://github.com/Yhoqw/Stonks_trader) <- This is here because this md file is also the md file tied to my obsidian for notes on this project
- [Game page](https://cluster.itch.io/stonk-trader)
