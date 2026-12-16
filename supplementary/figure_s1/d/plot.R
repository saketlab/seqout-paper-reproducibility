#!/usr/bin/env Rscript
suppressPackageStartupMessages({library(ggplot2); library(ggrastr)})

GREY <- "#b8bcc4"
HUE <- c(age = "#e377c2", sample_type = "#9467bd", tissue = "#2ca02c", cell_line = "#1f77b4",
         cell_type = "#17becf", phenotype = "#bcbd22", development_stage = "#ff7f0e",
         disease = "#d62728", genetic_modification = "#8c564b")
LABEL <- c(age = "age", sample_type = "sample type", tissue = "tissue", cell_line = "cell line",
           cell_type = "cell type", phenotype = "phenotype", development_stage = "developmental stage",
           disease = "disease", genetic_modification = "genetic modification")

d <- read.csv("umap_points.csv", stringsAsFactors = FALSE)
all <- d[d$route == "all", ]
eo <- d[d$route == "embedding_only", ]
bo <- d[d$route == "both", ]
fo <- d[d$route == "fuzzy_only", ]
key <- data.frame(x = all$x[1], y = all$y[1], k = "Fuzzy string match")
qx <- quantile(all$x, c(0.003, 0.997))
qy <- quantile(all$y, c(0.003, 0.997))

p <- ggplot() +
  rasterise(geom_point(aes(x, y), all, colour = GREY, size = 0.3, alpha = 0.6), dpi = 300, dev = "ragg") +
  rasterise(geom_point(aes(x, y, colour = attribute), eo, size = 0.9, alpha = 0.85), dpi = 300, dev = "ragg") +
  rasterise(geom_point(aes(x, y), fo, shape = 21, fill = NA, colour = "black", size = 1.1, stroke = 0.5),
            dpi = 300, dev = "ragg") +
  rasterise(geom_point(aes(x, y, fill = attribute), bo, shape = 21, colour = "black", size = 1.1, stroke = 0.4),
            dpi = 300, dev = "ragg") +
  geom_point(aes(x, y, shape = k), key, size = 0, stroke = 0) +
  scale_colour_manual(values = HUE, breaks = names(HUE), labels = LABEL[names(HUE)], name = NULL) +
  scale_fill_manual(values = HUE, guide = "none") +
  scale_shape_manual(values = 21, name = NULL,
                     guide = guide_legend(order = 2, override.aes = list(size = 2.2, stroke = 0.7, fill = NA))) +
  guides(colour = guide_legend(order = 1, nrow = 2, byrow = FALSE, override.aes = list(size = 2.2, alpha = 1))) +
  coord_cartesian(xlim = qx + c(-1, 1) * 0.04 * diff(qx), ylim = qy + c(-1, 1) * 0.04 * diff(qy)) +
  theme_void(base_family = "Arial") +
  theme(legend.position = "bottom", legend.text = element_text(size = 7),
        plot.margin = margin(8, 8, 8, 8))
ggsave("figure_s1d.pdf", p, width = 6, height = 6.4, device = function(filename, width, height, ...) grDevices::quartz(file = filename, type = "pdf", width = width, height = height))
