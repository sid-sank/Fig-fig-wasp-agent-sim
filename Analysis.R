rm(list = ls())
library(ggplot2)

df <- read.csv("Results.csv")


ggplot(df, aes(x = Day, y = Population_size, group = Iteration)) +
  geom_line(color = "darkgray", linewidth = 1) +
  stat_summary(geom = "line", aes(group = NULL), fun = mean, color = "black", linewidth = 1) +
  stat_summary(geom = "ribbon", aes(group = NULL), fun.data = mean_se, colour = "red", fill = "red", alpha = 0.2) +
  ylab("Population Size") +
  xlim(0, 200)
