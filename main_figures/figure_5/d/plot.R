#!/usr/bin/env Rscript
suppressPackageStartupMessages(library(ggplot2))

s <- read.csv("sex_calls.csv", check.names = FALSE)
s$agree <- tolower(s$stated_sex) == tolower(s$read_derived_sex)
r <- aggregate(agree ~ stated_sex, s, mean)
names(r)[2] <- "agreement"
r$conflict <- 1 - r$agreement
r <- r[order(-r$conflict), ]
r$y <- seq_len(nrow(r))

H <- 0.3
bars <- rbind(
  data.frame(y = r$y, xmin = -r$agreement, xmax = 0, state = "agreement"),
  data.frame(y = r$y, xmin = 0, xmax = r$conflict, state = "conflict"))

p <- ggplot() +
  geom_rect(data = bars, aes(xmin = xmin, xmax = xmax, ymin = y - H, ymax = y + H, fill = state)) +
  geom_vline(xintercept = 0, colour = "#333333", linewidth = 0.4) +
  geom_text(data = r, aes(x = conflict + 0.015, y = y, label = sprintf("%.1f%%", 100 * conflict)),
            hjust = 0, size = 3.3, fontface = "bold", colour = "#333333", family = "Arial") +
  annotate("text", x = -0.02, y = nrow(r) + 0.62, label = "In agreement", hjust = 1, size = 3.2,
           colour = "#3f6fb5", family = "Arial") +
  annotate("text", x = 0.02, y = nrow(r) + 0.62, label = "In conflict", hjust = 0, size = 3.2,
           colour = "#b23b3b", family = "Arial") +
  scale_fill_manual(values = c(agreement = "#3f6fb5", conflict = "#d65f5f"), guide = "none") +
  scale_x_continuous(limits = c(-1, 0.3), breaks = seq(-1, 0.25, 0.25),
                     labels = function(x) sprintf("%d%%", round(abs(100 * x)))) +
  scale_y_continuous(breaks = r$y, labels = sprintf("%s  %.1f%%", r$stated_sex, 100 * r$agreement),
                     expand = expansion(add = c(0.5, 0.9))) +
  labs(x = "Share of samples screened", y = NULL) +
  theme_minimal(base_size = 9, base_family = "Arial") +
  theme(panel.grid.major.y = element_blank(),
        panel.grid.minor = element_blank(),
        panel.grid.major.x = element_line(colour = "#eeeeee", linewidth = 0.3),
        axis.text.y = element_text(size = 9, colour = "#333333"),
        axis.text.x = element_text(size = 7.6, colour = "#333333"),
        axis.title.x = element_text(size = 8.2, colour = "#333333", margin = margin(t = 6)),
        plot.margin = margin(8, 10, 6, 8))
ggsave("figure_5d.pdf", p, width = 4.6, height = 2.2,
       device = function(filename, width, height, ...) grDevices::quartz(file = filename, type = "pdf", width = width, height = height))
