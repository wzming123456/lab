# PR: Add `--dry-run` to `send_events.py`

## Changes

- Add a `--dry-run` option that prints each event without sending an HTTP request.
- Mask the API key in dry-run output.

## Validation

- Ran `python .\lab\tools\send_events.py .\lab\data\events_day1.jsonl --dry-run` with a dummy `RELAY_API_KEY`.
- Confirmed the events were printed, the key was masked, and no connection error occurred.
- Did not start the service.
