# CLI Contract: metrics subcommand

## Command Signature

```
prometheus-cli metrics --url <URL> [--token <TOKEN>] [--filter <SUBSTRING>] [--csv <PATH>]
```

## Arguments

| Argument   | Source     | Required | Description |
|------------|-----------|----------|-------------|
| `--url`    | top-level | Yes      | Prometheus API base URL |
| `--token`  | top-level | No       | Bearer token (falls back to `oc whoami -t`) |
| `--filter` | subcommand| No       | Case-insensitive substring filter on metric name |
| `--csv`    | subcommand| No       | Path to write CSV output |

## Stdout Format

```
url: http://localhost:9090
filter: <filter_value>        # only if --filter used
total: <count>

name                          | type      | help
<metric_name>                 | <type>    | <help_text>
...
```

If `--csv` used, append:
```
csv: <path>
```

## CSV Format

```csv
name,type,help
<metric_name>,<type>,<help_text>
```

## Exit Codes

| Code | Meaning |
|------|---------|
| 0    | Success |
| 1    | Runtime error (connection, auth, API error) |
| 2    | Usage error (missing --url) |

## Error Output (stderr)

- Connection error: `Error: <requests exception message>`
- No --url: argparse usage error
- Empty result with filter: `No metrics found matching "<filter>".` (stdout, exit 0)
- Empty result without filter: `No metrics found.` (stdout, exit 0)
