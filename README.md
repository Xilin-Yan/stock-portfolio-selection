# Stock selection from company fundamentals

**Xilin Yan** · UC Berkeley

Once a model ranks the stocks, how much does position sizing change portfolio returns?

I compared classification and regression models using quarterly financial data from over 4,000 companies. To isolate the effect of position size, I kept each model's 12 highest-ranked stocks fixed within each validation fold and changed only their weights.

[Read the six-stage analysis](analysis.md) · [View the aggregate results](validation.csv) · [Check the calculations](summarize.py)

## Smaller losses came with more concentration

For one linear regression, moving from equal to geometric weights reduced the mean loss from **7.42% to 1.94%**. The top three stocks then accounted for **87.52%** of the portfolio. A second regression with different predictors reversed the result. Its mean loss increased from 11.14% to 13.43%.

![Five-fold mean returns and top-three concentration under equal, linear and geometric weighting](weighting.svg)

Both regressions use the same five folds. Each row shows the mean 12-month price return across those folds. The comparison covers one historical period, and all six mean returns were negative.

## Reproduce the chart

Run these commands from the repository root with Python 3.9 or later. No package installation or data download is required.

```sh
python3 summarize.py
python3 -m unittest -v
```

The original models ran in R. The Python script reads rounded returns from [validation.csv](validation.csv), computes concentration from the weighting rules and regenerates the chart. The tests check the weights, the concentration measures and the chart inputs.

The public files contain aggregate results and analysis. The licensed data, course materials and company-level selections are excluded.
