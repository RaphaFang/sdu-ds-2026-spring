# Gene sets and breast cancer relapse

The data holds gene activity from 286 people with breast cancer. In 69 of them the cancer later came back in the bones. Genes work in groups, called gene sets. We asked whether a whole set behaves differently in the two groups, and put the same question to two statistical tests:

- **GSEA** asks if the genes of a set gather at one end of a ranking of all 12,643 genes.
- **Hotelling's T²** asks if there is any difference between the two groups, in any mix of the genes.

This was an exercise in multivariate statistics by a team of three. I (Si-Yu Fang) did almost all of the work. Our professor gave us much of the code to start with.

## Result

We tested five gene sets. All five pass the T² test. In the report, two of them also pass GSEA. The tests disagree because they ask different questions. The report explains the many significant T² results by the large number of genes for so few patients. Another possible reason is that the two groups differ in many genes at once.

## Files

| File | What it does |
| --- | --- |
| `main.R` | Runs both tests on the five sets |
| `GSEA_functions.R` | Ranks the genes and computes the enrichment score |
| `hotelling.R` | Hotelling's T² for one and two samples |
| `specific_2_pathways.R` | A closer look at two sets |
| `result_viewing.ipynb` | Looks through the results |
| `lottery.R` | Draws the five sets for the team, as the assignment asked |
| `all the plot/`, `LDA/` | Heat maps and other plots |

## Running it

Change the folder in `setwd()` at the top of `main.R` and run it in R. It installs future.apply and purrr, and also needs car. The p-values for GSEA come from 10,000 shuffles of the patients, spread over the processor cores.

## Limits

This compares two tests. It says nothing about any one person, and a link between a gene set and relapse is not a cause.

Data: GSE2034 from the Gene Expression Omnibus and the Hallmark gene sets from the Molecular Signatures Database, both prepared by the course.
