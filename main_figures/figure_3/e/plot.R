source("../fig_style.R")
ret <- read.csv("data/retrieved.csv")
mc <- read.csv("data/mouse_concordance.csv")
mcf <- mc[mc$axis == "fibrosis", ]
per_fib <- read.csv("data/human_per_cohort_fib.csv", colClasses = c("character", "integer", rep("NULL", 5)))
human_n <- sum(per_fib$n[!duplicated(per_fib$study)])
n_cohorts <- length(unique(per_fib$study))
coh <- read.csv("data/human_cohorts.csv")
fib_studies <- coh$accession[coh$unit %in% per_fib$study]
held <- ret$held_out %in% c("True", TRUE)
seed <- ret$seed %in% c("True", TRUE)
ret$role <- ifelse(held, "Held-out validation cohort", ifelse(seed, "Seed",
            ifelse(ret$accession %in% fib_studies, "Human cohort, signature",
            ifelse(ret$accession %in% mcf$accession, "Mouse model comparison", "Other"))))
role_col <- c(Other = "#d9d8d4", `Mouse model comparison` = col_bm25, `Human cohort, signature` = col_emb,
              Seed = "white", `Held-out validation cohort` = ink)
ret$role <- factor(ret$role, names(role_col))
held_rank <- ret$retrieval_rank[held]
held_rank_ns <- sum(!seed & ret$retrieval_rank <= held_rank)
held_cos <- ret$cosine[held]
n_mouse_studies <- length(unique(mcf$accession))
p <- ggplot(ret, aes(retrieval_rank, cosine)) +
  geom_point(data = ret[ret$role == "Other", ], size = 0.35, colour = role_col["Other"]) +
  geom_point(data = ret[!ret$role %in% c("Other", "Seed"), ], aes(fill = role), shape = 21, size = 1.3, colour = "white", stroke = 0.2) +
  geom_point(data = ret[ret$role == "Seed", ], aes(fill = role), shape = 21, size = 1.3, colour = ink, stroke = 0.35) +
  annotate("segment", x = held_rank + 120, xend = held_rank + 12, y = held_cos, yend = held_cos, linewidth = 0.25,
           colour = ink, arrow = arrow(length = unit(0.8, "mm"), type = "closed")) +
  annotate("text", x = held_rank + 125, y = held_cos, hjust = 0, size = 5 / .pt,
           colour = ink, label = hy(sprintf("Held-out cohort GSE135251:\nnon-seed rank %d (rank %d overall)", held_rank_ns, held_rank))) +
  scale_fill_manual(values = role_col,
                    labels = hy(c(`Mouse model comparison` = sprintf("Mouse models (%d studies)", n_mouse_studies),
                               `Human cohort, signature` = sprintf("Human cohorts (%d; %d biopsies)", n_cohorts, human_n),
                               Seed = "Seed cohorts (query)", `Held-out validation cohort` = "Held-out cohort"))) +
  scale_x_continuous(breaks = c(1, 250, 500, 750, 1000)) +
  labs(title = "Text retrieval assembles a MASH atlas", x = "Rank among 1,000 neighbours of two seed cohorts",
       y = "Cosine similarity", fill = NULL) +
  base +
  theme(legend.position = c(0.98, 0.62), legend.justification = c(1, 1), legend.text = element_text(size = 5, colour = ink2),
        legend.key.size = unit(2.4, "mm"), legend.background = element_blank())
save_panel(p, "e", 67, 89)
