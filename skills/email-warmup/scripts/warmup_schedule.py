#!/usr/bin/env python3
"""Build a day by day warm up schedule for a new sending domain or dedicated IP.

Standard library only. You give the daily volume you need to reach, it gives the ramp.

    python warmup_schedule.py --target 40000
    python warmup_schedule.py --target 40000 --start 100 --growth 1.3 --days-per-step 2

The numbers are a plan, not a promise. Hold or step back whenever the stop rules at the
bottom of the output are hit. Exit code 0 means a schedule was printed, 2 means bad input.
"""
import argparse
import sys


def audience(volume, target, engaged_30, engaged_90):
    if engaged_30 or engaged_90:
        if engaged_30 and volume <= engaged_30:
            return "Opened or clicked in the last 30 days"
        if engaged_90 and volume <= engaged_90:
            return "Opened or clicked in the last 90 days"
        return "Everyone inside your sunset window"
    share = volume / target
    if share <= 0.25:
        return "Opened or clicked in the last 30 days"
    if share <= 0.60:
        return "Opened or clicked in the last 90 days"
    return "Everyone inside your sunset window"


def main():
    parser = argparse.ArgumentParser(description="Print a warm up schedule for a new domain or IP.")
    parser.add_argument("--target", type=int, required=True, help="emails per day you need to reach")
    parser.add_argument("--start", type=int, default=200, help="emails on day one (default 200)")
    parser.add_argument("--growth", type=float, default=1.5, help="multiply volume by this at each step (default 1.5, allowed 1.1 to 2.0)")
    parser.add_argument("--days-per-step", type=int, default=1, help="days to stay at each volume (default 1)")
    parser.add_argument("--engaged-30", type=int, default=0, help="how many contacts engaged in the last 30 days")
    parser.add_argument("--engaged-90", type=int, default=0, help="how many contacts engaged in the last 90 days")
    args = parser.parse_args()

    if args.start < 1 or args.target <= args.start:
        print("--target must be larger than --start, and --start at least 1.")
        return 2
    if not 1.1 <= args.growth <= 2.0:
        print("--growth must be between 1.1 and 2.0. More than doubling per step is how warm ups fail.")
        return 2
    if not 1 <= args.days_per_step <= 7:
        print("--days-per-step must be between 1 and 7.")
        return 2

    steps = []
    volume = float(args.start)
    while True:
        v = min(args.target, int(round(volume)))
        steps.append(v)
        if v >= args.target:
            break
        volume *= args.growth

    print("Warm up schedule to %s emails a day" % format(args.target, ","))
    print("Start %s, grow by %s at each step, %d day(s) per step" % (format(args.start, ","), ("%.2f" % args.growth).rstrip("0").rstrip("."), args.days_per_step))
    print()
    print("%-9s %-12s %-14s %s" % ("Day", "Send up to", "Running total", "Send to"))
    day = 1
    total = 0
    for v in steps:
        first = day
        last = day + args.days_per_step - 1
        total += v * args.days_per_step
        label = str(first) if first == last else "%d to %d" % (first, last)
        print("%-9s %-12s %-14s %s" % (label, format(v, ","), format(total, ","), audience(v, args.target, args.engaged_30, args.engaged_90)))
        day = last + 1
    days = day - 1
    print()
    print("Length                %d days, about %d week(s), %d steps" % (days, -(-days // 7), len(steps)))
    print("Per provider          Split each day in the same shares as your list (Gmail, Microsoft, Yahoo, Apple).")
    print("                      Never send a whole day to one provider.")
    print("Stop rules            Hold the same volume for two days, or drop back one step, when any of these happen")
    print("                      hard bounces over 2 percent of a send")
    print("                      spam complaints at 0.1 percent or more")
    print("                      a provider defers or blocks mail (4xx or 5xx replies that name rate or reputation)")
    print("                      opens or clicks at one provider fall sharply against the others")
    print("After the last day    Keep volume steady. A gap of 30 days or more means a short warm up again.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
