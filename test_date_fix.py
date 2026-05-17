#!/usr/bin/env python3

from datetime import datetime, timedelta

# Test F&O date calculation
period_days = 90  # 3 months
to_date = datetime(2024, 8, 26)
from_date = to_date - timedelta(days=period_days)

print('🔍 Fixed F&O Date Calculation:')
print(f'To Date: {to_date.date()}')
print(f'From Date: {from_date.date()}')
print(f'Days: {period_days}')
print('This should now work with real API!')
