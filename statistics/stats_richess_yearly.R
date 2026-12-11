## 0. Setup --------------------------------------------------------------
library(glmmTMB)   # model fitting
library(performance) # r2_nakagawa
library(car)       # Anova (Type III)
library(tidyr)

### data preparation

daily_presence_df <- read.csv("yearly_richness_global_df.csv")

n <- (length(daily_presence_df$prop))

daily_presence_df$temporal_log <- log10(1/(daily_presence_df$temporal))
daily_presence_df$spatial_log <- log10(1/(daily_presence_df$spatial))
daily_presence_df$prop <- (daily_presence_df$prop/100 * (n - 1) + 0.5) / n
daily_presence_df <- daily_presence_df[!is.na(daily_presence_df$prop), ]




## 1. Full model + one nested model per term -------------------------------
m_full <- glmmTMB(prop ~ proba * temporal_log * spatial_log + (1 | site),
                  family = beta_family(), data = daily_presence_df)
summary(m_full)
m_full$fit$convergence          # 0 = OK

## build the 7 terms of proba*temporal_log*spatial_log automatically
preds <- c("proba", "temporal_log", "spatial_log")

all_terms <- unlist(lapply(seq_along(preds), function(k)
  apply(combn(preds, k), 2, paste, collapse = ":")))
# "proba"  "temporal_log"  "spatial_log"  "proba:temporal_log"
# "proba:spatial_log"  "temporal_log:spatial_log"  "proba:temporal_log:spatial_log"

## random effects kept in EVERY model — species removed here
re_terms <- "(1|site)"

mods <- lapply(all_terms, function(t) {
  rhs <- paste(c(setdiff(all_terms, t), re_terms), collapse = " + ")
  glmmTMB(as.formula(paste("prop ~", rhs)),
          family = beta_family(),
          data   = daily_presence_df)
})
names(mods) <- all_terms
lab <- all_terms

## 2. Likelihood-ratio test for each term (unchanged) ----------------------
lrt <- function(big, small) {
  l1 <- logLik(big); l0 <- logLik(small)
  chi2 <- as.numeric(2 * (l1 - l0)); k <- attr(l1, "df") - attr(l0, "df")
  c(chi2 = chi2, df = k, p = pchisq(chi2, max(k, 1L), lower.tail = FALSE),
    dAIC = as.numeric(AIC(small) - AIC(big)))
}

## 3. Marginal R2 (unchanged) ---------------------------------------------
r2m <- function(x) {
  df <- tryCatch(as.data.frame(r2_nakagawa(x, by_group = FALSE)), error = function(e) NULL)
  if (is.null(df) || !nrow(df)) df <- tryCatch(as.data.frame(r2_nakagawa(x)), error = function(e) NULL)
  if (is.null(df)) return(NA_real_)
  cs <- grep("marg", names(df), ignore.case = TRUE, value = TRUE)
  cs <- cs[!grepl("adjust", cs, ignore.case = TRUE)]
  if (!length(cs)) return(NA_real_)
  suppressWarnings(as.numeric(df[[cs[1]]][1]))
}
R2 <- c(full = r2m(m_full), sapply(mods, r2m))

## 4. Assemble (all numeric by construction) ------------------------------
rows <- lapply(all_terms, function(t) {
  v <- lrt(m_full, mods[[t]])
  data.frame(term       = t,
             chi2       = as.numeric(v["chi2"]),
             df         = as.numeric(v["df"]),
             p          = as.numeric(v["p"]),
             dAIC       = as.numeric(v["dAIC"]),
             dR2_marg   = suppressWarnings(as.numeric(R2["full"] - R2[t])),
             stringsAsFactors = FALSE)
})
imp <- do.call(rbind, rows)
imp$full_r2         <- as.numeric(R2["full"])
imp$cohen_f2        <- imp$dR2_marg / (imp$full_r2 - imp$dR2_marg)
imp$rel_share_pct   <- 100 * imp$chi2 / sum(imp$chi2, na.rm = TRUE)
imp$Sig             <- ifelse(imp$p < .001, "***", ifelse(imp$p < .01, "**",
                                                          ifelse(imp$p < .05, "*", ifelse(imp$p < .1, ".", ""))))
imp <- imp[order(-imp$chi2), c("term", "chi2", "df", "p", "Sig", "dAIC",
                               "dR2_marg", "cohen_f2", "rel_share_pct")]
rownames(imp) <- NULL
print(imp, digits = 3)

## 5. Plot ---------------------------------------------------------------
barplot(imp$rel_share_pct, names.arg = gsub(":", "\u00d7", imp$term), col = "steelblue",
        las = 2, cex.names = .8,
        ylab = "Relative contribution (% of LR chi2)", main = "Fixed-effect terms")
abline(h = 100 / nrow(imp), lty = 2)






