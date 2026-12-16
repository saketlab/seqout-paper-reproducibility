source("../fig_style.R")
val <- read.csv("data/human_validation.csv")
grp <- c(control = "Control", NAFL = "NAFL", `NASH_F0-F1` = "NASH\nF0\u20131", NASH_F2 = "NASH\nF2",
         NASH_F3 = "NASH\nF3", NASH_F4 = "NASH\nF4")
val$group <- factor(val$group, names(grp))
nafld <- val$group != "control"
rho <- cor.test(val$fib_score[nafld], val$stage[nafld], method = "spearman", exact = FALSE)
sel <- nafld & (val$stage >= 3 | val$stage <= 1)
pos <- val$stage[sel] >= 3
rk <- rank(val$fib_score[sel])
auc <- (sum(rk[pos]) - sum(pos) * (sum(pos) + 1) / 2) / (sum(pos) * sum(!pos))
ramp <- c("#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#104281")
n_grp <- table(val$group)
p <- ggplot(val, aes(group, fib_score, fill = group)) +
  geom_boxplot(width = 0.6, linewidth = 0.3, outlier.shape = NA, colour = ink) +
  geom_point(position = position_jitter(width = 0.15, height = 0, seed = 42), size = 0.35, colour = ink2, alpha = 0.6) +
  scale_fill_manual(values = setNames(ramp, names(grp))) +
  scale_x_discrete(labels = sprintf("%s\n(%d)", grp, as.integer(n_grp))) +
  scale_y_continuous(labels = neg) +
  notes(0.6, max(val$fib_score) * 1.06,
        c(sprintf('"Spearman"~rho == "%.2f"~"with stage ("*italic(n) == %d*")"', rho$estimate, sum(nafld)),
          pm(rho$p.value), sprintf('"AUROC F3–4 vs F0–1" == "%.2f"', auc)), step = 0.3) +
  labs(title = "Signature validates on held-out biopsies", x = NULL,
       y = "Fibrosis signature score") +
  base + theme(axis.text.x = element_text(size = 4.8, lineheight = 0.85))
save_panel(p, "f", 58, 89)
