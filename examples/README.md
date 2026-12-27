# Example data

The sample CSV in this directory is synthetic and provided only to demonstrate the toolkit. It contains a repeated row and a missing value so profiling commands have visible findings.

Try:

```bash
excel-toolkit profile examples/sample_customers.csv
excel-toolkit clean examples/sample_customers.csv /tmp/customers-clean.csv --normalize-headers --trim-values
```
