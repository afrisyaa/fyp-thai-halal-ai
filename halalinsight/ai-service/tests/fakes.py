from workflow.nodes import Services


class FakeRepo:
    """In-memory stand-in for database.repository.Repository; records every call."""
    def __init__(self, fail_on=None):
        self.calls, self.fail_on = [], fail_on
        self.stored_decision = None

    def _rec(self, name, *a):
        if self.fail_on == name:
            raise RuntimeError(f"simulated DB failure in {name}")
        self.calls.append((name, a))

    def names(self):
        return [c[0] for c in self.calls]

    def save_assessment(self, *a): self._rec("save_assessment", *a)
    def set_workflow_status(self, pid, status): self._rec("set_workflow_status", pid, status)
    def open_verification(self, pid): self._rec("open_verification", pid)
    def record_verification(self, pid, staff_id, decision, remarks):
        self._rec("record_verification", pid, staff_id, decision, remarks)
        if self.stored_decision is None:          # first decision wins, like the real UPDATE ... WHERE Pending
            self.stored_decision = decision
        return self.stored_decision
    def save_analysis(self, *a): self._rec("save_analysis", *a)
    def mark_failed(self, pid, stage, msg): self._rec("mark_failed", pid, stage, msg)


MARKET = {"average_price": 6.5, "average_rating": 82.0, "trend_score": 55.0, "sentiment_score": 70.0,
          "demand_score": 60.0, "competition_score": 40.0, "marketability_score": 58.0,
          "marketability_status": "Moderate potential in Malaysian market"}


class Calls:
    def __init__(self): self.log = []


def make_services(statuses, calls=None, ocr_text="thai text", ocr_exc=None, classify_exc=None,
                  category="Snacks", category_exc=None, market_exc=None):
    calls = calls if calls is not None else Calls()

    def ocr(path):
        calls.log.append("ocr")
        if ocr_exc: raise ocr_exc
        return ocr_text

    def process_text(raw, product_name=""):
        calls.log.append("process_text")
        return "english", [f"ing{i}" for i in range(len(statuses))]

    def classify(ings):
        calls.log.append("classify")
        if classify_exc: raise classify_exc
        return [{"ingredient": i, "status": s, "confidence": 90.0} for i, s in zip(ings, statuses)]

    def categorize(name, text):
        calls.log.append("categorize")
        if category_exc: raise category_exc
        return category

    def market(text, cat):
        calls.log.append("market")
        if market_exc: raise market_exc
        return dict(MARKET)

    return Services(ocr, process_text, classify, categorize, market), calls


def fake_recommender(state):
    return {"text": "rec text", "source": "llm", "model": "phi3"}


BASE_STATE = {"product_id": 1, "distributor_id": 1, "product_name": "Chips", "image_path": "x.jpg"}
