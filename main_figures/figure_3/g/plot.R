source("../fig_style.R")
mc <- read.csv("data/mouse_concordance.csv")
mcf <- mc[mc$axis == "fibrosis", ]
med <- aggregate(rho ~ model, mcf, median)
med$n <- aggregate(rho ~ model, mcf, length)$rho
med <- med[order(med$rho), ]
mcf$model <- factor(mcf$model, med$model)
med$model <- factor(med$model, med$model)
x_n <- max(mcf$rho) + 0.13
p <- ggplot(mcf, aes(rho, model)) +
  geom_vline(xintercept = 0, linewidth = 0.3, colour = ink2) +
  geom_point(size = 0.8, shape = 21, fill = col_bm25, colour = "white", stroke = 0.15, alpha = 0.9) +
  geom_segment(data = med, aes(x = rho, xend = rho, y = as.integer(model) - 0.35, yend = as.integer(model) + 0.35),
               linewidth = 0.45, colour = ink) +
  geom_text(data = med, aes(x = x_n, label = n), hjust = 1, size = 4.6 / .pt, colour = ink2) +
  annotate("text", x = x_n, y = nrow(med) + 0.9, label = "n", hjust = 1, size = 4.6 / .pt,
           colour = ink2, fontface = "italic") +
  scale_x_continuous(limits = c(min(mcf$rho) - 0.02, max(mcf$rho) + 0.14), breaks = seq(-0.25, 0.5, 0.25), labels = neg) +
  scale_y_discrete(labels = hy) +
  coord_cartesian(clip = "off") +
  labs(title = "Mouse models vs human fibrosis", x = "Spearman with human signature\n(model vs control, per study)", y = NULL) +
  base + theme(axis.text.y = element_text(size = 4.8, colour = ink2), axis.line.y = element_blank(), axis.ticks.y = element_blank())
save_panel(p + theme(plot.title.position = "plot", axis.title.x = element_text(hjust = 1)), "g", 55, 89)
