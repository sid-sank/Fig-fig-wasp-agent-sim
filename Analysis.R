rm(list = ls())
library(ggplot2)
library(here)
library(tidyverse)
here::here()
setwd(here())

df <- read.csv("results/scenario_2_results.csv")

ggplot(df, aes(x = Day, y = Population_size, group = Iteration)) +
  geom_line(color = "darkgray", linewidth = 1, alpha = 0.5) +
  stat_summary(geom = "line", aes(group = NULL), fun = mean, color = "black", linewidth = 1) +
  stat_summary(geom = "ribbon", aes(group = NULL), fun.data = mean_se, colour = "red", fill = "red", alpha = 0.2) +
  ylab("Population Size") 

ggplot(df, aes(x = Day, y = Population_size, group = Iteration)) +
  geom_line(color = "darkgray", linewidth = 1, alpha = 0.5) +
  stat_smooth(geom = "smooth", aes(group = NULL), se = TRUE)
  
ggplot(df, aes(x = Day, y = receptive_trees, group = Iteration)) + 
  geom_line(color = "darkgray", linewidth = 1, alpha = 0.5, ) +
  stat_summary(geom = "line", aes(group = NULL), fun = mean, color = "black", linewidth = 1) +
  stat_summary(geom = "ribbon", aes(group = NULL), fun.data = mean_se, colour = "red", fill = "red", alpha = 0.2) 

scenarios <- list.files(path = here("results"), pattern = "*.csv", full.names = TRUE)
ldf <-  scenarios %>%
  map_dfr(~ read_csv(.), .id = "Scenario")

ggplot(ldf, aes(x = Day, y = Population_size, colour = Scenario, group = interaction(Scenario, Iteration))) +
  geom_line(linewidth = 1, alpha = 0.2) +
  geom_smooth(aes(group = Scenario), level = 0.9999) + 
  scale_fill_viridis_d()
  
