suppressPackageStartupMessages({
  library(ggplot2)
  library(ggpubr)
})

col_emb <- "#2a78d6"
col_bm25 <- "#eb6834"
col_rnd <- "#8c8c8c"
ink <- "#0b0b0b"
ink2 <- "#52514e"
base <- theme_pubr(base_size = 5) +
  theme(
    plot.title = element_blank(),
    axis.title = element_text(size = 5.5, colour = ink),
    axis.text = element_text(size = 5, colour = ink2),
    axis.line = element_line(linewidth = 0.25, colour = ink2),
    axis.ticks = element_line(linewidth = 0.25, colour = ink2),
    axis.ticks.length = unit(1, "mm"),
    legend.position = "none",
    plot.margin = margin(3, 4, 3, 3)
  )
pm <- function(p) {
  e <- floor(log10(p))
  if (e >= -2) return(sprintf('italic(P) == "%s"', format(signif(p, 2))))
  sprintf('italic(P) == "%.1f" %%*%% 10^%d', p / 10^e, e)
}
neg <- function(x) sub("^-", "–", format(x, trim = TRUE))
hy <- function(x) if (is.character(x)) gsub("-", "­", x, fixed = TRUE) else x
labs <- function(...) do.call(ggplot2::labs, lapply(list(...), hy))
ci95 <- function(v) data.frame(mean = mean(v), lo = mean(v) - 1.96 * sd(v) / sqrt(length(v)),
                               hi = mean(v) + 1.96 * sd(v) / sqrt(length(v)))
notes <- function(x, y, lines, step, hjust = 0) lapply(seq_along(lines), function(i)
  annotate("text", x = x, y = y - (i - 1) * step, label = lines[i], parse = TRUE, hjust = hjust,
           vjust = 1, size = 5 / .pt, colour = ink2))

wilcox_p <- function(x, y) {
  d <- x - y
  d <- d[!is.na(d) & d != 0]
  n <- length(d)
  r <- rank(abs(d))
  tie <- table(r)
  s2 <- n * (n + 1) * (2 * n + 1) / 24 - sum(tie^3 - tie) / 48
  V <- sum(r[d > 0])
  z <- (V - n * (n + 1) / 4 - sign(V - n * (n + 1) / 4) * 0.5) / sqrt(s2)
  2 * pnorm(-abs(z))
}
stopifnot(abs(wilcox_p(c(3, 5, 1, 8, 2, 9, 4), c(1, 2, 2, 3, 1, 4, 5)) - 0.10516) < 1e-4)

save_pdf <- function(p, file, w, h) ggsave(file, p, width = w, height = h, units = "mm", encoding = "WinAnsi.enc")
save_panel <- function(p, letter, w, h) {
    save_pdf(p, sprintf("figure_3%s.pdf", letter), w, h)
}
