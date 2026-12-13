from datetime import datetime, timedelta
from django.utils import timezone

from workpermit.utils.constants import (
    DAY_END,DAY_SHIFT,DAY_START,
    NIGHT_END, NIGHT_SHIFT, NIGHT_START
)
from workpermit.errors import ExtensionLimitExceededError

def get_shift(dt):
   local_time = timezone.localtime(dt).time()
   if DAY_START <= local_time < DAY_END:
       return DAY_SHIFT
   return NIGHT_SHIFT

def get_shift_bounds(dt):
    local_time = timezone.localtime(dt).time()
    local_date = timezone.localtime(dt).date()
    prev_date = local_date - timedelta(days=1)
    next_date = local_date + timedelta(days=1)

    if DAY_START <= local_time < DAY_END:
        shift_start = timezone.make_aware(datetime.combine(local_date, DAY_START))
        shift_end = timezone.make_aware(datetime.combine(local_date, DAY_END))
    elif local_time < NIGHT_END:
        shift_start = timezone.make_aware(datetime.combine(prev_date, NIGHT_START))
        shift_end = timezone.make_aware(datetime.combine(local_date, NIGHT_END))
    else: 
        shift_start = timezone.make_aware(datetime.combine(local_date, NIGHT_START))
        shift_end = timezone.make_aware(datetime.combine(next_date, NIGHT_END))

    return (shift_start, shift_end)

def get_next_window(work_start_datetime, work_end_datetime, extensions_count=0):
    base_start, base_end = get_shift_bounds(work_start_datetime)
    shift = timedelta(days=extensions_count+1)
    start = base_start + shift
    end = base_end + shift

    if end > work_end_datetime:
        raise ExtensionLimitExceededError(
            f'Окно продление {end} превышает срок наряд-допуска {work_end_datetime}'
        )

    return start, end
