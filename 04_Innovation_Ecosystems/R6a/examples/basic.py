"""Run from R6a root: python -m examples.basic"""
from bridgewell_innovation import load_portfolio, enumerate_plans, choose
data=load_portfolio("data/portfolio.json")
plans=enumerate_plans(data)
print(choose(plans,data["profiles"]["balanced"],budget=70,days=36,minimum=3))
