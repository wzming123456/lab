import threading

BUCKETS = (0.005, 0.01, 0.05, 0.1, 0.5, 1.0)


class Metrics:
    """Counters and one latency histogram in Prometheus text format."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._counters: dict[tuple[str, tuple], float] = {}
        self._hist_counts = [0] * len(BUCKETS)
        self._hist_sum = 0.0
        self._hist_total = 0

    def inc(self, name: str, value: float = 1, **labels) -> None:
        key = (name, tuple(sorted(labels.items())))
        with self._lock:
            self._counters[key] = self._counters.get(key, 0) + value

    def observe_seconds(self, seconds: float) -> None:
        with self._lock:
            self._hist_total += 1
            self._hist_sum += seconds
            for i, bound in enumerate(BUCKETS):
                if seconds <= bound:
                    self._hist_counts[i] += 1

    def get(self, name: str, **labels) -> float:
        key = (name, tuple(sorted(labels.items())))
        with self._lock:
            return self._counters.get(key, 0)

    def render(self) -> str:
        lines = []
        with self._lock:
            for (name, labels), value in sorted(self._counters.items()):
                label_text = ",".join(f'{k}="{v}"' for k, v in labels)
                suffix = "{" + label_text + "}" if label_text else ""
                lines.append(f"{name}{suffix} {value:g}")
            for bound, count in zip(BUCKETS, self._hist_counts):
                lines.append(f'relay_request_seconds_bucket{{le="{bound}"}} {count}')
            lines.append(f'relay_request_seconds_bucket{{le="+Inf"}} {self._hist_total}')
            lines.append(f"relay_request_seconds_sum {self._hist_sum:.6f}")
            lines.append(f"relay_request_seconds_count {self._hist_total}")
        return "\n".join(lines) + "\n"
