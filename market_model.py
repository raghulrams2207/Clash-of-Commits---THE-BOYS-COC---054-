from dataclasses import dataclass
from math import ceil, isfinite

from engine import demand_paths


@dataclass(frozen=True)
class MarketInputs:
    cash: int
    setup: int
    low: int
    typical: int
    high: int
    price: float
    unit_cost: float
    fixed_cost: float
    marketing: float
    orders_per_thousand: float
    capacity: int
    competition_loss: float
    price_elasticity: float


@dataclass(frozen=True)
class Scenario:
    name: str
    demand_adjustment: float = 0
    price_adjustment: float = 0
    supply_adjustment: float = 0
    competitor_adjustment: float = 0
    marketing_adjustment: float = 0
    capital_adjustment: float = 0


DEFAULT_SCENARIOS = (
    Scenario("Worst case", -0.25, 0, 0.15, 0.10),
    Scenario("Realistic"),
    Scenario("Best case", 0.20, 0, -0.05, -0.05),
)


@dataclass(frozen=True)
class ScenarioResult:
    name: str
    starting_cash: float
    monthly_price: float
    monthly_unit_cost: float
    competition_loss: float
    capacity: int
    survival: float
    average_months_funded: float
    average_orders_lost: float
    revenue: tuple
    profit: tuple
    cash: tuple
    average_sales: tuple[float, ...]
    break_even_units: tuple[int | None, ...]
    first_profitable_month: int | None
    setup_payback_month: int | None


def run_market_case(inputs, scenario, *, runs=1_000, cost_multipliers=None):
    if runs < 1:
        raise ValueError("Use at least one demand simulation.")
    factors = cost_multipliers if cost_multipliers is not None else [(1.0, 1.0)] * 12
    if len(factors) != 12 or any(not isfinite(factor) or factor <= 0 for pair in factors for factor in pair):
        raise ValueError("Supply 12 months of positive, finite cost factors.")
    if not all(isfinite(value) and value >= -1 for value in (
        scenario.demand_adjustment, scenario.price_adjustment, scenario.supply_adjustment,
        scenario.marketing_adjustment, scenario.capital_adjustment,
    )) or not isfinite(scenario.competitor_adjustment):
        raise ValueError("Changes must be finite, and a cost, price, demand, or capital cut cannot exceed 100%.")
    starting_cash = inputs.cash * (1 + scenario.capital_adjustment) - inputs.setup
    price = inputs.price * (1 + scenario.price_adjustment)
    unit_cost = inputs.unit_cost * (1 + scenario.supply_adjustment)
    marketing = inputs.marketing * (1 + scenario.marketing_adjustment)
    loss = min(1.0, max(0.0, inputs.competition_loss + scenario.competitor_adjustment))
    demand_factor = (1 + scenario.demand_adjustment) * max(
        0.0, 1 - scenario.price_adjustment * inputs.price_elasticity
    )
    extra_orders = marketing / 1_000 * inputs.orders_per_thousand
    revenue = [0.0] * 12
    profit = [0.0] * 12
    balances = [0.0] * 12
    fulfilled_units = [0] * 12
    costs = [(unit_cost * unit_factor, inputs.fixed_cost * fixed_factor + marketing)
             for unit_factor, fixed_factor in factors]
    break_even_units = tuple(
        ceil(overhead / (price - per_unit)) if price > per_unit else None
        for per_unit, overhead in costs
    )
    lost_orders = funded_months = survivors = 0

    for orders_by_month in demand_paths(inputs.low, inputs.typical, inputs.high, runs):
        cash = starting_cash
        stays_funded = cash >= 0
        for month, (base_orders, (per_unit, overhead)) in enumerate(zip(orders_by_month, costs)):
            demand = round((base_orders * demand_factor + extra_orders) * (1 - loss))
            fulfilled = min(demand, inputs.capacity) if inputs.capacity else demand
            sales = fulfilled * price
            operating_profit = sales - fulfilled * per_unit - overhead
            cash += operating_profit
            stays_funded = stays_funded and cash >= 0
            funded_months += stays_funded
            lost_orders += demand - fulfilled
            fulfilled_units[month] += fulfilled
            revenue[month] += sales
            profit[month] += operating_profit
            balances[month] += cash
        survivors += stays_funded

    mean_profit = tuple(value / runs for value in profit)
    first_profitable = next((i for i, value in enumerate(mean_profit, 1) if value > 0), None)
    cumulative_profit = 0.0
    payback = 0 if inputs.setup == 0 else None
    for month, value in enumerate(mean_profit, 1):
        cumulative_profit += value
        if payback is None and cumulative_profit >= inputs.setup:
            payback = month

    return ScenarioResult(
        scenario.name, starting_cash, price, unit_cost, loss, inputs.capacity,
        survivors / runs, funded_months / runs, lost_orders / runs,
        tuple(value / runs for value in revenue), mean_profit,
        (starting_cash, *(value / runs for value in balances)),
        tuple(value / runs for value in fulfilled_units), break_even_units,
        first_profitable, payback,
    )
