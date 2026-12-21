# M3-CRETE contribution printer

The [Sunnyday Technologies profile](https://github.com/sunnyday-technologies) shows an illustrated M3-CRETE gantry printing a rolling activity calendar. The motion is an illustration and does not represent machine instructions or physical print speeds.

Each column represents one Sunday-to-Saturday week. The tiles show 0, 1–2, 3–5, 6–10 or 11+ commits per day. Higher counts produce brighter, taller stacks. A reduced-motion preference shows the finished print.

The data comes from [GitHub repository statistics](https://docs.github.com/en/rest/metrics/statistics#get-the-last-year-of-commit-activity). The generator combines non-merge commits on the default branches of public Sunnyday Technologies projects. It excludes forks, archived, empty and disabled repositories and this profile repository. The date range is the intersection of GitHub’s weekly snapshots through the current UTC day. GitHub can take time to refresh statistics.

[Refresh the artwork](https://github.com/sunnyday-technologies/.github/actions/workflows/printer.yml) runs daily at 12:23 UTC and can also run manually on main. Only the standalone SVG is written to the printer-art branch. Failed or incomplete runs leave the last successful image in place. No other repository needs a workflow.

For a local preview, run these commands from the repository root with Python 3.10+ and an authenticated GitHub CLI.

```sh
python3 -B printer/test_printer.py
python3 -B printer/collect.py
python3 -B printer/render.py
```

The local outputs are calendar.json and m3-crete.svg. Keep generated files off main.
