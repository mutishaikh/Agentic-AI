class PlannerAgent:
    name = "planner"
    def plan(self, query: str):
        return [
            ("retrieve", {"query": query}),
            ("extract_pico", {}),
            ("cohort_check", {}),
            ("safety_review", {}),
            ("draft_brief", {}),
            ("publish", {"channel": "file"}),
        ]
