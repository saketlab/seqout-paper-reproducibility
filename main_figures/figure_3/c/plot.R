source("../fig_style.R")
pq <- read.csv("data/eval_per_query.csv")
cc <- pq[!is.na(pq$auc_cos_match_r) & !is.na(pq$auc_bm25_match_r), ]
wc <- wilcox_p(cc$auc_cos_match_r, cc$auc_bm25_match_r)
wins <- sum(cc$auc_cos_match_r > cc$auc_bm25_match_r)
p <- ggplot(cc, aes(auc_bm25_match_r, auc_cos_match_r)) +
  geom_abline(slope = 1, intercept = 0, linewidth = 0.3, colour = ink2, linetype = "22") +
  geom_point(size = 0.9, shape = 21, fill = col_emb, colour = "white", stroke = 0.15, alpha = 0.9) +
  coord_equal(xlim = c(0.3, 1), ylim = c(0.3, 1)) +
  labs(title = "Per-query AUROC", x = "AUROC, BM25", y = "AUROC, embedding",
       subtitle = parse(text = sprintf('"Embedding higher: %d/%d;"~%s', wins, nrow(cc), pm(wc)))) +
  base + theme(plot.subtitle = element_text(size = 5, colour = ink2, hjust = 0, margin = margin(b = 2)))
save_panel(p, "c", 43, 61)
