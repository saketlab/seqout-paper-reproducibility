source("../fig_style.R")
hp <- read.csv("data/human_pathways.csv")
h <- hp[hp$collection == "hallmark" & hp$padj < 0.05, ]
rows <- c(head(h$pathway[order(-h$nes)][h$nes[order(-h$nes)] > 0], 10), h$pathway[h$nes < 0][order(h$nes[h$nes < 0])])
mp <- read.csv("data/mouse_pathways_hallmark.csv")
mc <- read.csv("data/mouse_concordance.csv")
mc <- mc[mc$axis == "fibrosis", c("id", "model", "rho")]
n <- table(mc$model)
mc <- mc[mc$model %in% names(n)[n >= 2], ]
ord <- aggregate(rho ~ model, mc, median)
ord <- ord$model[order(-ord$rho)]
m <- merge(mp[mp$pathway %in% rows, c("id", "pathway", "nes")], mc, by = "id")
mm <- aggregate(nes ~ pathway + model, m, median)
wrap <- function(x) vapply(strwrap(x, 12, simplify = FALSE), paste, "", collapse = "\n")
col_lab <- c(human = "Human\nfibrosis", setNames(sprintf("%s\n(%d)", wrap(ord), as.integer(n[ord])), ord))
d <- rbind(data.frame(pathway = h$pathway, model = "human", nes = h$nes)[h$pathway %in% rows, ], mm)
d$model <- factor(d$model, names(col_lab))
d$pathway <- factor(d$pathway, rev(rows))
pretty <- function(p) {
  p <- tolower(gsub("_", " ", sub("^HALLMARK_", "", p)))
  p <- paste0(toupper(substr(p, 1, 1)), substr(p, 2, nchar(p)))
  p <- gsub("^Tnfa\\b", "TNF-alpha", p); p <- gsub("\\bnfkb\\b", "NF-kB", p)
  p <- gsub("^Il6 jak stat3\\b", "IL6–JAK–STAT3", p); p <- gsub("^E2f\\b", "E2F", p)
  p <- gsub("^G2m\\b", "G2M", p); p <- gsub("^P53\\b", "p53", p)
  p <- gsub("^Il2 stat5\\b", "IL2\u2013STAT5", p); p <- gsub("^Kras\\b", "KRAS", p); p <- gsub("^Mtorc1\\b", "mTORC1", p)
  p <- gsub("^Pi3k akt mtor\\b", "PI3K\u2013AKT\u2013mTOR", p); p <- gsub("^Tgf beta\\b", "TGF-beta", p); p <- gsub("^Il6\\b", "IL6", p)
  p <- sub("^Epithelial mesenchymal", "Epithelial–mesenchymal", p)
  sub("signaling", "signalling", p)
}
lim <- 3
p <- ggplot(d, aes(model, pathway, fill = pmax(pmin(nes, lim), -lim))) +
  geom_tile(colour = "white", linewidth = 0.4) +
  geom_vline(xintercept = 1.5, linewidth = 0.5, colour = ink) +
  scale_fill_gradient2(low = "#2166ac", mid = "#f7f7f7", high = "#b2182b", midpoint = 0, limits = c(-lim, lim),
                       breaks = c(-3, 0, 3), labels = c("–3", "0", "3"), name = "NES") +
  scale_x_discrete(labels = hy(col_lab), position = "top", expand = c(0, 0)) +
  scale_y_discrete(labels = function(x) hy(pretty(x)), expand = c(0, 0)) +
  labs(title = "Pathways of human fibrosis reproduced by mouse models (Hallmark GSEA)", x = NULL, y = NULL) +
  base +
  theme(axis.line = element_blank(), axis.ticks = element_blank(),
        axis.text.x.top = element_text(size = 4.8, colour = ink2, lineheight = 0.85, vjust = 0),
        axis.text.y = element_text(size = 5, colour = ink2),
        legend.position = "right", legend.title = element_text(size = 5, colour = ink),
        legend.text = element_text(size = 5, colour = ink2),
        legend.key.width = unit(2, "mm"), legend.key.height = unit(5, "mm"))
save_panel(p, "h", 180, 62)
