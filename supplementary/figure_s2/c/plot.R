#!/usr/bin/env Rscript
suppressPackageStartupMessages({
  library(ggplot2)
  library(scales)
})

theme_set(theme_classic(base_size = 10, base_family = "Arial") +
  theme(axis.title = element_text(size = 9), axis.text = element_text(size = 8, colour = "black"), legend.position = "none"))
pdf_device <- function(filename, width, height, ...)
  grDevices::quartz(file = filename, type = "pdf", width = width, height = height)

d <- read.csv("format.csv", stringsAsFactors = FALSE)
d$fmt <- factor(d$fmt, levels = d$fmt[order(d$n_files)])
p <- ggplot(d, aes(x = fmt, y = n_files)) +
  geom_col(width = 0.6, fill = "#3f6fb5") +
  geom_text(aes(label = comma(n_files)), hjust = -0.15, size = 2.8, family = "Arial") +
  coord_flip() +
  scale_y_continuous(labels = comma, breaks = seq(0, 12000, 4000), expand = expansion(mult = c(0, 0.25))) +
  labs(x = NULL, y = "files")
ggsave("figure_s2c.pdf", p, width = 3.4, height = 2.6, device = pdf_device)
