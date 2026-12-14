# balance_observer.py


class IBalanceObserver:
    def update(self, balance_report, transaction):
        """Handle balance updates."""
        raise NotImplementedError("Subclasses must implement update method.")


class PrintObserver(IBalanceObserver):
    def update(self, balance_report, transaction):
        """Print balance update message."""
        print(
            f"balance was updated to ${balance_report.total_balance}. "
            f"applied transaction: {transaction}"
        )


class LowBalanceAlertObserver(IBalanceObserver):
    def __init__(self, threshold):
        self.threshold = threshold
        self.alert_triggered = False

    def update(self, balance_report, transaction):
        self.alert_triggered = balance_report.total_balance < self.threshold
        if self.alert_triggered:
            print(f"Low balance alert: ${balance_report.total_balance}")
