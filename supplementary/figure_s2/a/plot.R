#!/usr/bin/env Rscript
suppressPackageStartupMessages({
  library(ggplot2)
  library(scales)
})

theme_set(theme_classic(base_size = 10, base_family = "Arial") +
  theme(axis.title = element_text(size = 9), axis.text = element_text(size = 8, colour = "black"), legend.position = "none"))
pdf_device <- function(filename, width, height, ...)
  grDevices::quartz(file = filename, type = "pdf", width = width, height = height)

d <- read.csv("gene_family_month.csv", stringsAsFactors = FALSE)
d$month_name <- factor(d$month_name, levels = d$month_name)
d$is_known <- ifelse(nzchar(d$known_family), "known", "other")
p <- ggplot(d, aes(x = month_name, y = n_hits, fill = is_known)) +
  geom_col(width = 0.7) +
  scale_fill_manual(values = c(known = "#3f6fb5", other = "#5b6770")) +
  scale_y_continuous(labels = comma, expand = expansion(mult = c(0, 0.12))) +
  labs(x = NULL, y = "corrupted-cell count (sampled)")
ggsave("figure_s2a.pdf", p, width = 3.4, height = 2.6, device = pdf_device)
