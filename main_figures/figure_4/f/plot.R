#!/usr/bin/env Rscript
suppressPackageStartupMessages(library(ggplot2))

ETHNICITIES <- c("Caucasian / White / European" = "White", "East Asian" = "East Asian",
                 "Black / African American" = "Black/\nAfrican\nAmerican", "Asian" = "Asian",
                 "Hispanic or Latino" = "Hispanic/\nLatine", "Han Chinese" = "Han\nChinese")
DISEASE_LABELS <- c("lung cancer (incl. adenocarcinoma, NSCLC)" = "Lung cancer",
                    "B-cell chronic lymphocytic leukemia" = "BCLL")

grid <- read.csv("disease_ethnicity_grid.csv", stringsAsFactors = FALSE)
dis <- read.csv("disease_order.csv", stringsAsFactors = FALSE)
dis <- dis$disease[order(dis$rank)]
label <- ifelse(dis %in% names(DISEASE_LABELS), DISEASE_LABELS[dis],
                paste0(toupper(substr(dis, 1, 1)), substr(dis, 2, nchar(dis))))

grid <- grid[grid$ethnicity %in% names(ETHNICITIES), ]
grid$ethnicity <- factor(ETHNICITIES[grid$ethnicity], levels = ETHNICITIES)
grid$disease <- factor(grid$disease, levels = rev(dis), labels = rev(label))

p <- ggplot(grid, aes(ethnicity, disease, fill = n)) +
  geom_tile(colour = "white", linewidth = 0.4) +
  scale_fill_gradientn(colours = c("#eef3fa", "#b7cbe6", "#7f9fd0", "#3f6fb5", "#16316b"),
                       transform = "log10", breaks = c(1, 10, 100),
                       labels = expression(10^0, 10^1, 10^2), name = "Number of samples") +
  scale_x_discrete(position = "top", drop = FALSE, expand = expansion(0)) +
  scale_y_discrete(drop = FALSE, expand = expansion(0)) +
  labs(x = NULL, y = NULL) +
  guides(fill = guide_colourbar(title.position = "bottom", title.hjust = 0.5,
                                barwidth = grid::unit(55, "mm"), barheight = grid::unit(2, "mm"))) +
  theme_minimal(base_size = 9, base_family = "Arial") +
  theme(panel.grid = element_blank(),
        axis.text.x.top = element_text(size = 8, colour = "#444444", lineheight = 0.85, vjust = 0),
        axis.text.y = element_text(size = 8, colour = "#444444"),
        axis.ticks = element_blank(),
        legend.position = "bottom",
        legend.title = element_text(size = 8, colour = "#444444"),
        legend.text = element_text(size = 7, colour = "#555555"),
        plot.margin = margin(4, 4, 2, 4))
ggsave("figure_4f.pdf", p, width = 4.4, height = 5.6,
       device = function(filename, width, height, ...) grDevices::quartz(file = filename, type = "pdf", width = width, height = height))
