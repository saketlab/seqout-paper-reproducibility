source("../fig_style.R")
pq <- read.csv("data/eval_per_query.csv")
nq <- nrow(pq)
stopifnot(nq == 300)
ks <- c(10, 25, 50, 100)
meth <- c(embedding = "Embedding", bm25 = "BM25", random = "Random")

a_df <- do.call(rbind, lapply(names(meth), function(m) do.call(rbind, lapply(ks, function(k) {
  v <- pq[[sprintf("p%d_match_r_%s", k, m)]]
  data.frame(method = m, k = k, ci95(v[!is.na(v)]))
}))))
w10 <- wilcox_p(pq$p10_match_r_embedding, pq$p10_match_r_bm25)
w100 <- wilcox_p(pq$p100_match_r_embedding, pq$p100_match_r_bm25)
lab_a <- a_df[a_df$k == 100, ]
p <- ggplot(a_df, aes(k, mean, colour = method)) +
  geom_hline(yintercept = 0.05, linetype = "22", linewidth = 0.25, colour = col_rnd) +
  geom_errorbar(aes(ymin = lo, ymax = hi), width = 3, linewidth = 0.3) +
  geom_line(linewidth = 0.5) +
  geom_point(size = 1.1) +
  geom_text(data = lab_a, aes(label = meth[method], y = ifelse(method == "bm25", lo - 0.03, hi + 0.03)),
            hjust = 1, size = 5 / .pt, colour = ink) +
  annotate("text", x = 10, y = 0.025, label = "chance (5%)", hjust = 0, size = 5 / .pt, colour = ink2) +
  scale_colour_manual(values = c(embedding = col_emb, bm25 = col_bm25, random = col_rnd)) +
  scale_x_continuous(breaks = ks) +
  coord_cartesian(xlim = c(8, 100)) +
  scale_y_continuous(labels = scales::percent_format(accuracy = 1), limits = c(0, NA), expand = expansion(mult = c(0, 0.05))) +
  labs(title = "Related studies among top hits", x = "Top k retrieved studies",
       y = "Biologically related (%)") +
  notes(100, 0.215, c('"Embedding vs BM25"', paste0('italic(k) == 10*":"~', pm(w10)),
                      paste0('italic(k) == 100*":"~', pm(w100))), step = 0.037, hjust = 1) +
  base
save_panel(p, "a", 48, 61)
