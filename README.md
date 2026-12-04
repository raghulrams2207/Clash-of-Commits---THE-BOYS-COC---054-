# StartupStressTest

A Streamlit app that stress-tests 12 months of business cash flow across
1,000 simulated demand scenarios. It estimates funding needs and compares
operating changes, loan payments, and seasonal demand.

## Run on a Windows laptop

Install Python 3.13, extract the ZIP, and open PowerShell in the extracted folder.
Run these commands:

    py -3.13 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m pytest -q
    .\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8513

Open http://localhost:8513. The presets, simulation, and local advisor work
without an API key. For optional Gemini features, set GEMINI_API_KEY in the
PowerShell tab that launches Streamlit. The demo presets are editable estimates.

## Three-minute demo

- **0:00–0:30** — Introduce the cloud kitchen and enter or load its assumptions.
  Explain that each simulation uses a different sequence of monthly demand.
- **0:30–1:15** — Run the default Cloud kitchen preset. Show 35.0% survival,
  the cash chart, and the additional INR 72,840 needed for 90% simulated survival.
- **1:15–2:00** — Show the price comparison and state that it holds demand
  constant. Then show that adding INR 75,000 as owner cash gives 90.9% survival
  while borrowing the same amount under the demo terms gives 65.1%.
- **2:00–2:35** — Show the verdict. Explain why more cash buys time while the
  typical month still loses INR 18,000.
- **2:35–3:00** — Ask the advisor how many orders are needed to break even.
  Show the answer, 539 orders per month, and close with which assumption
  you would validate before spending money.

## Market simulation

Choose a business preset and enter equipment, deposits, permits and other launch costs.
The model deducts these costs once before month one. In Customer and competitor evidence,
record pilot sales and operating days or import a date-and-quantity CSV including
zero-sales days. Enter comparable local offers in INR with a source and a matching selling unit.
Select the pilot demand or the competitor median to apply it to the model.

Edit the three cases in Market assumptions and scenarios, then run 1,000 simulations.
Each case uses the same demand draws. Revenue, profit and payback summarize the average
path. Survival counts runs that stay funded in every month. Capacity limits fulfilled
orders and marketing spend affects both demand and monthly costs. The monthly forecast
shows average sales and whole units required to break even, using that month's
unit costs, fixed costs and marketing spend. Action comparisons
use the same inputs as the realistic case and show simulated changes in profit and survival.

Use the sidebar to create, save and compare business workspaces. Their data stays in
businesses.sqlite3 alongside the app. Explore CPI, USD/INR and Brent forecasts to inspect
sources, observation dates and backtest error. Refresh public macro data requires internet.
The London inflation comparison uses the three forecast rows supplied for the demo.
The built-in advisor works offline. The optional Ollama advisor explains the last
completed simulation through a model running on the same laptop.

### Local advisor setup

Install [Ollama for Windows](https://ollama.com/download/windows) and open it,
then run `ollama pull qwen2.5:1.5b` in PowerShell. Run a simulation and choose
**Ollama** in **Ask the advisor**. Pick an installed model and ask a question.
Use **Refresh local models** after starting Ollama or downloading a model.
If the model is unavailable, chat displays an answer labeled **Built-in advisor**.

## Research CSV formats

- Customer evidence uses customer, need, evidence type, source and notes.
  The notes can capture sample sizes and what participants said.
- Competitor offers use competitor, offer, locality, selling unit, price,
  currency and source. The benchmark uses sourced offers in the exact target
  locality with the same selling unit and INR currency.
- Sales uses date and quantity. Include dates with zero sales and use a record id
  column to distinguish otherwise identical transactions on the same day.
  The pilot projects observed sales per operating day into the planned month.

### Train a demand forecast

Open **Train and backtest a demand forecast** in the dashboard. Select a public sample
or upload a date,quantity CSV containing at least 84 consecutive calendar days.
The forecast trains a ridge regression on recent demand and weekday features. It
selects the projection method on an earlier validation period and evaluates both
methods on the final 20% of dates. The reported errors are one-day-ahead errors,
with prior actual observations available. The 28-day projection recursively uses
earlier forecasts after the last observed date.

Public data in demand_samples.json are daily aggregates shared under CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/).

- Chen, D. (2015). Online Retail. UCI Machine Learning Repository.
  https://doi.org/10.24432/C5BW33. Daily gross units, excluding cancelled invoices
  and nonpositive quantities. No-transaction dates are zero and the final partial
  date is excluded.
- Fanaee-T, H. (2013). Bike Sharing Dataset. UCI Machine Learning Repository.
  https://doi.org/10.24432/C5W894. Capital Bikeshare daily rental totals.
- Sathishkumar, V. E., Park, J., and Cho, Y. (2020). Seoul Bike Sharing Demand.
  UCI Machine Learning Repository. https://doi.org/10.24432/C5F62R.
  Hourly rental counts summed by date.

The sample builder can regenerate these aggregates using the original UCI archives
named retail.zip, bike.zip, and seoul.zip. Install openpyxl for the retail workbook.
The app runs directly from the included aggregates.

