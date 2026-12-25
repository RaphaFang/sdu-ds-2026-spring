# Estimating body fat with a tape measure

Measuring body fat properly needs special equipment. This project builds two formulas that estimate it from height, age and at most three tape measurements, one for men and one for women. The full report is [`main.pdf`](main.pdf).

## Result

| | Men | Women |
| --- | --- | --- |
| Uses | height, waist, age, wrist | height, waist, hip, knee |
| Variation explained (R²) | 73% | 65% |
| Typical error | 4.1 points | 3.5 points |
| People in the final model | 249 | 184 |

The waist matters most for both. One more centimetre adds about 0.74 points of body fat for men and 0.36 for women, if everything else stays the same.

For one person the true value is usually within about 8 points for men and 7 for women. This is a rough guide and not a measurement.

## How I built it

1. A principal component plot and a t-test showed that men and women needed separate formulas.
2. I narrowed the measurements down with variance inflation factors, lasso and stepwise regression.
3. I checked the residuals and removed three men: one listed as 75 cm tall, one with 0% body fat, and one extreme case that pulled the line.
4. I tested the formulas on example people, including very slim and very large ones, where they get worse.

## Files

| File | What it does |
| --- | --- |
| `main.R` | The whole analysis, step by step |
| `main.Rmd`, `main.pdf` | The report |
| `plot/` | Diagnostic and prediction plots |
| `analysis.ipynb`, `dump_code.R` | Notes and earlier attempts |

## Running it

The course provided the data, so it is not included here. The script expects it at `data/examdata.csv` and `data/examdata2.csv`. Change the folder in `setwd()` at the top of `main.R`. It uses the R packages car, glmnet, dplyr, ggplot2 and MASS.
