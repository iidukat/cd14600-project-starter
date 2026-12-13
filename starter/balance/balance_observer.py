# balance_observer.py


class IBalanceObserver:
    def update(self, balance_report, transaction):
        """Handle balance updates."""
        raise NotImplementedError("Subclasses must implement update method.")


class PrintObserver(IBalanceObserver):
    def update(self, balance_report, transaction):
        """Print balance update message."""
        print(
            f"balance was updated to ${balance_report.total_balance}. applied transaction: {transaction}')"
        )


class LowBalanceAlertObserver(IBalanceObserver):
    def __init__(self, threshold):
        self.threshold = threshold
        self.alert_triggered = False

    def update(self, balance_report, transaction):
        self.alert_triggered = balance_report.total_balance < self.threshold
