#!/usr/bin/env Rscript
suppressPackageStartupMessages({
  library(ggplot2)
  library(scales)
})

theme_set(theme_classic(base_size = 10, base_family = "Arial") +
  theme(axis.title = element_text(size = 9), axis.text = element_text(size = 8, colour = "black"), legend.position = "none"))
pdf_device <- function(filename, width, height, ...)
  grDevices::quartz(file = filename, type = "pdf", width = width, height = height)

d <- read.csv("archive_scale.csv", stringsAsFactors = FALSE)
d$archive <- c(geo = "GEO", arrayexpress = "ArrayExpress", gea = "GEA")[d$archive]
d$archive <- factor(d$archive, levels = d$archive[order(-d$n_studies_affected)])
p <- ggplot(d, aes(x = archive, y = n_studies_affected)) +
  geom_col(width = 0.6, fill = "#3f6fb5") +
  geom_text(aes(label = comma(n_studies_affected)), vjust = -0.4, size = 2.8, family = "Arial") +
  scale_y_continuous(labels = comma, expand = expansion(mult = c(0, 0.15))) +
  labs(x = NULL, y = "studies affected")
ggsave("figure_s2b.pdf", p, width = 3.4, height = 2.6, device = pdf_device)
