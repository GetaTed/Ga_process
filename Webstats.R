# this scripts is for preparing the monthly Webstats for Cathy

library(dplyr)
library(tidyverse)
library(reshape2)
library(writexl)


rm(list = ls())

# set the directory to where you have your files saved
setwd("../Webstats/")

events <- read.csv("../2021/compiled/downloads/July.csv", stringsAsFactors = FALSE)

events <- subset(events, events$Event.Label!="FALSE")


# get the unique event categories 
Event_category <- unique(events$Event.Category)

#create a list of lists based on each event category
Report <- list()
for ( i in 1:length(Event_category)){
  
  Report[[i]]<- subset(events, Event.Category==Event_category[i])
  
}
# change the list names
names(Report) <- Event_category
# unlist the list to multiple dataframes
list2env(Report, .GlobalEnv)


# get all the download files
dd<- mget(ls(pattern = "*ownload")) %>% bind_rows()
# separate the download sources
dd$Source <- str_extract(dd$Event.Label,"casreferencelist|DataonICE|UserGuides|dynamic|MOA|TemplateAssayFileForIVIVE|invivo_overlay")
# rename them to proper names and remove the extra text from them
dd$Source <- gsub("casreferencelist", "Chemical Quick Lists", dd$Source)
dd$Source <- gsub("DataonICE", "Data Sets", dd$Source)
dd$Source <- gsub ("dynamic", "Results Download", dd$Source)
dd$Source <- gsub ("invivo_overlay", "IVIVE Template", dd$Source)
dd$Source <- gsub ("TemplateAssayFileForIVIVE", "IVIVE Template", dd$Source)
dd$Event.Label<- gsub("https://ice.ntp.niehs.nih.gov/downloads/casreferencelists/", "", dd$Event.Label)
dd$Event.Label<- gsub("https://ice.ntp.niehs.nih.gov/downloads/DataonICE/", "", dd$Event.Label)
dd$Event.Label<- gsub("https://ice.ntp.niehs.nih.gov/downloads/UserGuides/", "", dd$Event.Label)
dd$Event.Label <- gsub(".*/","",dd$Event.Label)
dd$Event.Label<- gsub("%20", " ", dd$Event.Label)

# remove the extra info from the file names
dd2 <- as.data.frame(sapply(dd, function(x) gsub("2021.*.xlsx", ".xlsx", x )))
dd2 <- as.data.frame(sapply(dd2, function(x) gsub("2021.*.txt", ".txt", x )))
dd2 <- as.data.frame(sapply(dd2, function(x) gsub("2021.*.pdf", ".pdf", x )))
colnames(dd2)<- c("Page_Title","Page","Event_Category","Event_Action", "File_Name", "Number_of_Downloads" , "Source")

dd2a <- dd2[,-1]

# make sure the counts are numeric
dd2a$Number_of_Downloads<- as.numeric(dd2a$Number_of_Download)
# group the files counts with same name 
dd3a<- dd2a %>% group_by(Source, File_Name) %>% summarize(Number_of_Downloads = sum(Number_of_Downloads))

#dd3 <- subset( dd3a, Source == "Data Sets" | Source== "Chemical Quick Lists" | Source =="MOA")

write_xlsx(dd3a, "webstats_July.xlsx")
