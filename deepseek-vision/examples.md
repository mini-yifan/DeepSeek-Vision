# Examples: deepseek-vision usage

## Example 0: Switching the vision model and thinking mode

By default this uses Alibaba Cloud Bailian `qwen3.7-flash` with deep thinking enabled:

```bash
export VISION_API_URL="https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
export VISION_API_KEY="sk-Your-API-Key"
export VISION_MODEL="qwen3.7-flash"
export VISION_THINKING="on"
sh scripts/describe.sh /tmp/screenshot.png --question "What is in this image?"
```

Disable deep thinking:

```bash
export VISION_THINKING="off"
```

For other OpenAI-compatible providers, replace `VISION_API_URL`, `VISION_API_KEY`, and `VISION_MODEL`. If the provider controls reasoning via `reasoning_effort`:

```bash
export VISION_THINKING_PARAM="reasoning_effort"
export VISION_THINKING_ON_VALUE="high"
export VISION_THINKING_OFF_VALUE="none"
```

## Example 1: Webpage screenshot analysis

User question: "What buttons are in this screenshot and where are they?"

```bash
sh scripts/describe.sh /tmp/webpage.png --question "What buttons are in this screenshot and where are they?"
```

Expected output (illustrative):

```
<vision-context>
image_overview: A homepage screenshot of an e-commerce site; a navigation bar at the top and a product list in the middle.
visible_text: "Home" "Categories" "Cart(3)" "Search" "Buy Now" "¥299"
objects_and_layout: The top navigation bar contains 4 links; the page middle has 6 product cards, each with an image, a title, a price, and a "Buy Now" button.
charts_or_data: none.
user_request: Find all buttons in the screenshot and their positions.
user_request_answer: There are 5 main buttons: "Home", "Categories", and "Cart" navigation buttons at the top, "Search" on the right side of the navigation bar, and a "Buy Now" button at the bottom right of each product card.
evidence: All buttons have a clearly visible rounded-border style and legible text labels.
uncertainty: The number badge on "Cart" may indicate an unread count; this cannot be fully confirmed.
</vision-context>
```

## Example 2: Game screen analysis

User question: "How many zombies are on screen now and which row is under the most pressure?"

```bash
sh scripts/describe.sh /tmp/game_screen.png --question "How many zombies are on screen now and which row is under the most pressure?"
```

Expected output (illustrative):

```
<vision-context>
image_overview: A Plants vs. Zombies game screen with a 5-row, 9-column lawn grid.
visible_text: "Sun: 150" "Wave 3 incoming" "Pause"
objects_and_layout: Row 2 has 2 zombies (near column 6), row 4 has 3 zombies (near column 7), rows 1, 3, and 5 have none; sunflowers are in column 5 and peashooters in column 2.
charts_or_data: Sun count in the top left is 150.
user_request: Count the zombies and determine which row is under the most pressure.
user_request_answer: 5 zombies in total. Row 4 is under the most pressure (3 zombies advancing closest to the left), so reinforcing that row first is recommended.
evidence: Row 4 has the most zombies and the smallest x coordinates (closest to the house).
uncertainty: There may be zombies beyond the right edge of the screen that have not yet entered the frame.
</vision-context>
```

## Example 3: UI design draft analysis (with coordinates, for automated clicking)

User question: "According to the design, what are the coordinates of the login button?"

```bash
sh scripts/describe.sh /tmp/login_design.png --question "What are the coordinates of the login button?" --coords
```

Expected output (illustrative):

```
<vision-context>
image_overview: A mobile login page design draft on a dark background.
visible_text: "Welcome back" "Phone" "Verification code" "Log in" "Sign up"
objects_and_layout: A welcome title at the top, two input fields in the middle, and a primary "Log in" button with a "Sign up" text link at the bottom.
charts_or_data: none.
user_request: Get the coordinates of the login button.
user_request_answer: The login button is centered near the bottom of the screen at (200, 850).
evidence: The button has a full-width highlighted style with centered text.
uncertainty: Coordinates are normalized to a 1000x1000 design; they must be scaled to the actual screen.
</vision-context>

<visual-primitives coord="norm-1000" box_order="xyxy">
- v1 | type: box | box: [80, 820, 920, 880] | ref: login button | confidence: 0.97 | grounding: native
</visual-primitives>
```

Scale to a 375x812 pixel screen: `x = 80/1000*375 = 30`, `y = 820/1000*812 ≈ 666`, so the button center is roughly (188, 690).

## Failure scenario example

Output when the vision model is unavailable (exit code 1, stderr):

```
VISION_UNAVAILABLE: vision API HTTP 429
```

The main model (DeepSeek) should respond: "Sorry, I currently cannot get the content of this image (the vision service is rate-limited). Please try again later or check the vision model configuration."
