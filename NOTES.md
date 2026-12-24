# What I checked, and what the agent got wrong

## What the agent got wrong
Two things, both caught by running the code instead of trusting the summary.

1. **A wrong car ID.** The agent's first read-through (and my own brief) named VOS-1390 as one of the four "impossible" rows in `fleet_history.csv`, where `km_since_service` is bigger than `odometer_km`. When `analyze.py` printed the rows, the fourth one was VOS-1479 (4,841 km on the odometer, 6,258 km since service). VOS-1390 is fine (16,610 vs 15,128). The agent had listed it from a quick scan instead of computing it.
2. **A wrong expected number in the new test.** The agent first wrote the missing-reading test expecting an average wear of 59.67. That number belongs to `verify.py`'s own two cars (14,900 km and 3,000 km). The test's cars are 14,900 km and 3,400 km, so the average is 61.0. I only saw this because I worked the sum by hand before running it.

Also, the agent's first pass said nothing about `"%d%%"` in `print_report`. Fixing the maths alone would still have printed 59 instead of 59.7, so the format string had to change too.

## What I checked before I accepted its work
- The wear bug: `wear_percent(14900, 15000)` now gives 99.33, and `VOS-4471` is flagged. `wear_percent` is `km * 100 / interval`, so there is no rounding step left.
- The rules are untouched: `SERVICE_INTERVAL_KM = 15000` and `WARN_AT_PERCENT = 80` in `km_wachter.py`, and `settings.cfg` was not edited. `verify.py` compares both and passes.
- A car with no `last_service_km` is neither treated as 0 km nor crashes anything. `needs_service` returns False and `car_wear` returns None. The report leaves such a car out of the average wear but still counts it in the fleet size.
- The miles bug: `MILES_PER_KM` was 1.609, which is km per mile, so the UK report overstated distance by about 2.6 times. It is now 0.621371, and 100 km reads about 62.1 miles.
- I ran the pytest functions, `analyze.py` and `python verify.py` and read the printed results myself.

## What the data actually said
Of 120 cars, 26 broke down. The obvious-looking columns do not predict it: total mileage (`odometer_km`, correlation 0.00) and `age_years` (-0.00) are almost identical for the cars that broke down and the ones that did not. What does matter is kilometres since the last service (0.40), then average daily km (0.25) and load factor (0.22).

Breakdown rate climbs steeply with km since service: 3% under 5,000 km, 53% over 12,000 km. The 80% rule flags 32 cars and catches 17 of the 26 breakdowns, so 9 happen before the rule would warn. That is the gap the risk score is meant to cover. The sample is small (120 cars) and four rows are physically impossible (VOS-1032, VOS-1130, VOS-1479, VOS-1633), so I treat the weights as a first guide, not a proven model.
