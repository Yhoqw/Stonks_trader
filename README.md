# Stonk Trader

Stonk Trader is a single-player desktop stock-trading simulator built with Python and Pygame. It generates fictional stock price movements, displays their recent history, and lets you practice buying and selling shares with a simulated portfolio.

This is a simulation: it does not use live market data, connect to a broker, or provide financial advice.

## Features

- Eight selectable stocks with simulated prices that update once per second.
- A live Pygame chart showing price history, a 20-period simple moving average, and the latest price change.
- A simulated portfolio with cash, share holdings, total value, and profit or loss.
- Mouse and keyboard controls, plus optional click and background audio.
- A window that scales its layout and opens within the available desktop area.
- The Stonks logo as the desktop window icon and browser favicon.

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

- [Source repository](https://github.com/Yhoqw/Stonks_trader)
- [Game page](https://cluster.itch.io/stonk-trader)
