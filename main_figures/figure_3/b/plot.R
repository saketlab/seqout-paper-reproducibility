source("../fig_style.R")
suppressPackageStartupMessages(library(arrow))
cand <- read_parquet("data/candidates.parquet")
bio <- read_parquet("data/biosim.parquet")
meth <- c(embedding = "Embedding", bm25 = "BM25")
d <- merge(cand[cand$leak == "" & cand$method %in% c("embedding", "bm25", "random"), ], bio, by = c("query", "candidate"))
bins <- c(0, 10, 25, 50, 75, 100)
binlab <- c("1–10", "11–25", "26–50", "51–75", "76–100")
d$bin <- cut(d$rank, bins, labels = binlab)
qb <- aggregate(match_r ~ query + method + bin, d[d$method != "random", ], mean)
b_df <- do.call(rbind, lapply(split(qb, list(qb$method, qb$bin), drop = TRUE), function(x)
  data.frame(method = x$method[1], bin = x$bin[1], ci95(x$match_r))))
rnd <- ci95(aggregate(match_r ~ query, d[d$method == "random", ], mean)$match_r)
b_df$x <- as.integer(b_df$bin)
p <- ggplot(b_df, aes(x, mean, colour = method)) +
  annotate("rect", xmin = 0.6, xmax = 5.4, ymin = rnd$lo, ymax = rnd$hi, fill = col_rnd, alpha = 0.35) +
  annotate("text", x = 5.4, y = rnd$hi + 0.006, label = "Random", hjust = 1, vjust = 0, size = 5 / .pt,
           colour = ink) +
  geom_errorbar(aes(ymin = lo, ymax = hi), width = 0.15, linewidth = 0.3) +
  geom_line(linewidth = 0.5) +
  geom_point(size = 1.1) +
  geom_text(data = b_df[b_df$x == 1, ], aes(x = 1.12, y = mean + ifelse(method == "embedding", 0.025, -0.03),
            label = meth[method]), hjust = 0, size = 5 / .pt, colour = ink) +
  scale_colour_manual(values = c(embedding = col_emb, bm25 = col_bm25)) +
  scale_x_continuous(breaks = 1:5, labels = binlab) +
  labs(title = "Similarity falls with text rank", x = "Text-similarity rank",
       y = "Expression similarity (r)") +
  base
save_panel(p, "b", 48, 61)
