"""The trading pipeline's shared stages (phase 2 of the plan): setups, decisions, strategy registry.

crawler -> setup (each strategy writes candidates to one setups file) -> decision (shared safety gate,
later the strategy allocator) -> executor (orders) -> reviewer -> overseer.
"""
