# Chocolate Product Comparison Dashboard

An interactive dashboard built with **Python** and **Shiny for Python**. It presents the results of a market research study in which 150 respondents each tasted 3 chocolate products and rated them.

## What the dashboard shows

A filter row at the top (Product, Overall Liking score, Purchase Intent score) controls all four cards below it.

| Card | What it shows |
|------|---------------|
| **Mean Scores** | Average score per product. Choose Overall Liking or Purchase Intent with the radio buttons. |
| **Top box %** | Percentage of respondents giving a high score: Overall Liking 7-9, Purchase Intent 4-5. Both measures are shown together. |
| **Descriptors (% of 1s)** | For each product, the percentage of respondents who chose each of the 14 taste/texture words. |
| **Product Superior** | Finds the product with the highest mean Overall Liking and tests whether it is "Superior" or "Not superior", with p-values. |

If the filters leave no data, every card shows: *"No data for these filters. Please change the filters."*

## Project structure

```
.
├── app.py               # Shiny app: layout, filters, charts and tables
├── analysis.py          # Data loading and all calculations
├── requirements.txt     # Python packages with pinned versions
├── README.md
└── data/
    └── Junior_Automation_Engineer_Exercise.xlsx   # Study data
```

The data file is read with a relative path, so the app runs from any location as long as the `data/` folder stays next to `app.py`.

## Requirements

- **Python 3.10.10 or newer**
- `pip` (included with Python)

## Installation and running

### 1. Get the code

```bash
git clone https://github.com/kanyakornju/product-comparison-dashboard
cd product-comparison-dashboard
```

### 2. Create a virtual environment

**Windows (PowerShell or Command Prompt):**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install the packages

```bash
pip install -r requirements.txt
```

### 4. Check the data file

Make sure `Junior_Automation_Engineer_Exercise.xlsx` is inside the `data/` folder.

### 5. Run the app

```bash
shiny run app.py
```

Then open **http://127.0.0.1:8000** in your browser. Stop the app with `Ctrl + C` in the terminal.

## How the numbers are calculated

- **Mean scores:** the average of the chosen measure, per product, using the filtered rows.
- **Top box %:** respondents in the top box divided by respondents with a score for that product, times 100.
- **Descriptors:** the mean of the 0/1 values for each word, times 100 (the percentage of 1s), per product.
- **Superior test:**
  1. Find the product with the highest mean Overall Liking.
  2. Compare it with each of the other two products using a **paired, one-tailed t-test** (`scipy.stats.ttest_rel`, `alternative="greater"`).
  3. Each test uses only respondents who have a score for **both** products being compared.
  4. The product is **Superior** only if **both** p-values are below **0.05** (95% confidence level). Otherwise it is **Not superior**.
  5. If fewer than 3 products are available, or there are fewer than 2 paired respondents, a message is shown instead of a result.

## Assumptions

- Filters are applied to individual rows (one row = one respondent tasting one product). A respondent can therefore be kept for one product and removed for another.
- Duplicate rows for the same respondent and product are dropped when the data is loaded.
- Product codes in the `Data` sheet are replaced with the names from the `Product_Codes` sheet.

## Troubleshooting

- **`ModuleNotFoundError`:** the virtual environment is not active, or `pip install -r requirements.txt` has not been run.
- **`FileNotFoundError` for the Excel file:** check the file is in `data/` and its name matches exactly.
- **Port already in use:** run `shiny run App.py --port 8080`.
- **Package install fails on your Python version:** use the Python version listed under Requirements.

## Use of AI tools

### Use of AI tools

I had not built a Python dashboard before, so I used AI tools and online resources throughout. I made the decisions and checked the results myself.

### Choosing the framework

I used Gemini, Claude and ChatGPT, together with Google, and YouTube, to compare Python dashboard libraries.
I chose Shiny for Python because its reactive model is the same as Shiny for R, which I want to learn next.

### Designing

I sketched the layout of the dashboard by hand first (filter row and 2 x 2 grid of cards).

### Writing the code

I asked Claude to guide me step by step through starting the app and building each part, and I wrote the code myself while following those steps.
When the code was finished, I asked Claude to review it against the exercise requirements and to suggest test cases.
