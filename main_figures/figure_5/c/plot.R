#!/usr/bin/env Rscript
suppressPackageStartupMessages(library(ggplot2))

s <- read.csv("chemistry_calls.csv", check.names = FALSE)
n <- table(s$harmonised_chemistry)
k <- s[s$state == "in conflict", ]
seg <- as.data.frame(table(label = k$harmonised_chemistry, call = k$read_derived_chemistry),
                     stringsAsFactors = FALSE)
seg <- seg[seg$Freq > 0, ]
seg$share <- seg$Freq / as.numeric(n[seg$label])
tot <- aggregate(share ~ label, seg, sum)
tot <- tot[order(tot$share), ]

CALLS <- c("10x Chromium 3' v1" = "#4ac0b9", "10x Chromium 3' v2" = "#508b52",
           "10x Chromium 3' v3" = "#3f6fb5", "10x Chromium 3' v4 (GEM-X)" = "#ba9ae0",
           "10x Chromium 3' v2 or 10x Chromium 5' v1" = "#cea359",
           "10x Chromium 5' v1" = "#ae6349", "10x Chromium 5' v2" = "#999999",
           "10x Chromium 5' v3" = "#e18ea8")
SHORT <- sub("^10x Chromium ", "", sub("10x Chromium 3' v2 or 10x Chromium 5' v1", "3' v2 or 5' v1", names(CALLS)))
names(SHORT) <- names(CALLS)
present <- names(CALLS)[names(CALLS) %in% seg$call]
seg$call <- factor(seg$call, levels = rev(present))
seg$label <- factor(seg$label, levels = tot$label)

p <- ggplot(seg, aes(x = share, y = label, fill = call, group = call)) +
  geom_col(width = 0.62, colour = "white", linewidth = 0.6, position = position_stack(reverse = TRUE)) +
  scale_fill_manual(values = CALLS, labels = SHORT[present], breaks = present,
                    name = "Read-derived chemistry") +
  scale_x_continuous(limits = c(0, 0.42), breaks = seq(0, 0.4, 0.1), labels = scales::percent,
                     expand = c(0, 0)) +
  labs(x = "Samples with chemistry conflicts (%)", y = NULL) +
  theme_minimal(base_size = 9, base_family = "Arial") +
  theme(
    panel.grid.major.y = element_blank(),
    panel.grid.minor = element_blank(),
    panel.grid.major.x = element_line(colour = "#eeeeee", linewidth = 0.3),
    axis.text.y = element_text(size = 9, colour = "#333333"),
    axis.text.x = element_text(size = 7.6, colour = "#333333"),
    axis.title.x = element_text(size = 8.2, colour = "#333333", margin = margin(t = 6)),
    legend.title = element_text(size = 8, colour = "#444444"),
    legend.text = element_text(size = 7.8, colour = "#333333"),
    legend.key.size = grid::unit(3.6, "mm"),
    legend.position = "right",
    legend.justification = "top",
    plot.margin = margin(8, 10, 6, 8))
ggsave("figure_5c.pdf", p, width = 6.8, height = 3.0, device = function(filename, width, height, ...) grDevices::quartz(file = filename, type = "pdf", width = width, height = height))
