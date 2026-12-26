# Base R cross-check of the illustrative unweighted logistic regression.
# Usage: Rscript scripts/analyze_demo.R analysis.csv r_odds_ratios.csv
args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 2) stop("Provide analysis.csv and output.csv paths.")
d <- read.csv(args[1], stringsAsFactors = FALSE)
required <- c("upf_band", "age_years", "current_smoker", "inactive", "elevated_hscrp")
if (!all(required %in% names(d))) stop("Missing required analysis columns.")
if (anyNA(d[required])) stop("Missing values in analysis input.")
bands <- c("0-<20", "20-<40", "40-<60", "60-<80", "80-100")
if (!all(d$upf_band %in% bands) || !(bands[1] %in% d$upf_band)) stop("Invalid or missing reference exposure band.")
if (!all(d$elevated_hscrp %in% c(0, 1)) || length(unique(d$elevated_hscrp)) != 2) stop("Binary outcome requires both classes.")
d$upf_band <- droplevels(factor(d$upf_band, levels = bands))
d$age_per_10_years <- d$age_years / 10
fit <- glm(elevated_hscrp ~ upf_band + age_per_10_years + current_smoker + inactive,
           family = binomial(), data = d)
if (!fit$converged || anyNA(coef(fit)) || any(abs(coef(fit)) > 20)) stop("Unstable or non-converged model.")
coeff <- summary(fit)$coefficients
names_out <- rownames(coeff)
names_out[names_out == "(Intercept)"] <- "intercept"
names_out <- sub("^upf_band", "upf_band:", names_out)
output <- data.frame(term = names_out, log_odds = coeff[, 1], standard_error = coeff[, 2],
                     odds_ratio = exp(coeff[, 1]),
                     ci95_lower = exp(coeff[, 1] - qnorm(.975) * coeff[, 2]),
                     ci95_upper = exp(coeff[, 1] + qnorm(.975) * coeff[, 2]), p_value = coeff[, 4])
write.csv(output, args[2], row.names = FALSE)
