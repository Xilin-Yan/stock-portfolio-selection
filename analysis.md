# From financial statements to a ranked portfolio

[Project overview](README.md) · [Aggregate results](validation.csv)

## 1. What did the sample look like?

I joined four quarters of company fundamentals from Compustat, accessed through WRDS, to prices one year later. Each row represented a company. I measured growth as the change in price divided by the starting price.

About 28% of the companies in this sample gained value. A small number of very large gains pulled the mean above the median. This made the order of the highest-ranked companies particularly important for a concentrated portfolio.

## 2. How did I prepare the predictors?

I set aside company identifiers and future outcomes, removed sparse variables and filled missing values. I dropped constant columns and standardized the remaining numeric variables before applying principal component analysis (PCA).

The components compressed many correlated accounting measures into a few predictors. PCA preserves directions with high variance, which leaves an empirical question about whether those directions also help rank future returns.

## 3. Could a classifier identify large gains?

I used predicted probabilities to rank companies and a separate cutoff to turn probabilities into yes or no predictions. In a Naive Bayes experiment, the cutoff changed accuracy substantially while the selected stocks stayed the same.

The reason is simple. If two stocks have scores of 0.67 and 0.62, raising the cutoff from 0.60 to 0.70 changes both predicted labels. The first stock still ranks above the second. A higher classification accuracy can therefore leave the portfolio unchanged.

## 4. Did lower prediction error improve selection?

I also predicted the size of the price change directly. Several linear regressions had nearly identical root mean squared error across the sample, yet their top-ranked portfolios had different returns. An error on a low-ranked stock contributes to the overall error even when it has no effect on the selected portfolio.

I compared the rankings using five-fold cross-validation. In each fold I trained on four groups, ranked the held-out group and measured the weighted price return of the highest-ranked stocks. The two examples below illustrate how the choice of predictors can change the effect of weighting.

## 5. How did I score new companies?

I aligned the candidate data to the training columns and reused the fitted imputation values, scaling and PCA transformation. I then ranked the candidates and checked that the selected companies were distinct and the weights summed to one.

The separate candidate portfolio has no measured realized return in this analysis. All performance figures here come from validation on historical data.

## 6. What happened when the weights changed?

For each ranking I compared equal weights, weights that decrease linearly by rank, and geometric weights that halve with every step. I normalized each set to sum to one.

| Weighting | Primary model | Alternate model | Top three share | Effective holdings |
| --- | ---: | ---: | ---: | ---: |
| Equal | −7.42% | −11.14% | 25.00% | 12.00 |
| Linear | −4.42% | −10.53% | 42.31% | 9.36 |
| Geometric | −1.94% | −13.43% | 87.52% | 3.00 |

Both columns report the mean of five portfolio returns, rounded to two decimals. The primary and alternate models are linear regressions using different subsets of the principal components. I selected the pair to illustrate sensitivity to the ranking. These results do not establish a winner across all models.

I calculated effective holdings as the reciprocal of the sum of squared portfolio weights. By this measure, the 12-stock geometric portfolio concentrated capital about as heavily as three equal positions. The measure captures position size alone and ignores correlations between stocks.

## What I would change in a second study

I fitted preprocessing and PCA before dividing the original sample into folds. This allowed the distribution of the held-out predictors to influence the transformations. Each fold also covered the same market period.

For a stronger test, I would fit all transformations inside each training fold, reserve a later year for evaluation, and compare the strategy with a broad benchmark after transaction costs.
