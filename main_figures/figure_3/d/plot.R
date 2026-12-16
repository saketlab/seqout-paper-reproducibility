source("../fig_style.R")
pq <- read.csv("data/eval_per_query.csv")
nq <- nrow(pq)
lv <- c("Embedding\n| BM25", "BM25\n| embedding")
dd <- rbind(data.frame(score = lv[1], r = pq$partial_cos_match_r),
            data.frame(score = lv[2], r = pq$partial_bm25_match_r))
dd <- dd[!is.na(dd$r), ]
dd$score <- factor(dd$score, lv)
wd <- wilcox_p(pq$partial_cos_match_r, pq$partial_bm25_match_r)
pos_e <- sum(pq$partial_cos_match_r > 0, na.rm = TRUE)
p <- ggplot(dd, aes(score, r, fill = score)) +
  geom_hline(yintercept = 0, linewidth = 0.3, colour = ink2) +
  geom_violin(width = 0.8, linewidth = 0.25, colour = NA, alpha = 0.35, scale = "width") +
  geom_boxplot(width = 0.22, linewidth = 0.3, outlier.shape = NA, colour = ink, fill = "white") +
  scale_fill_manual(values = c(col_emb, col_bm25)) +
  notes(1.5, max(dd$r) * 1.32, c(paste0('"Paired"~', pm(wd)), sprintf('"embedding > 0 in %d/%d"', pos_e, nq)),
        step = 0.11, hjust = 0.5) +
  scale_y_continuous(limits = c(min(dd$r), max(dd$r) * 1.34), labels = neg) +
  labs(title = "Signal beyond keywords", x = NULL, y = "Partial rank correlation\nwith expression similarity") +
  base
save_panel(p, "d", 41, 61)
