process_assay_search <- function(chemical_search, Tag_tree) {
  
  # Step 1: Filter for assay events
  assay_search <- chemical_search[which(chemical_search$Event.Action == "assay_selected_for_query"), ]
  
  # Step 2: Match Event.Type using Tag_tree
  assay_search$Event.Type <- as.character(Tag_tree$Event.Type[match(assay_search$Event.Label, Tag_tree$Event.Label)])
  
  # Step 3: Summarize event counts
  assay_search <- assay_search %>%
    dplyr::group_by(Event.Label, Category, Event.Type) %>%
    dplyr::summarize(Total.Events = sum(Event.count), .groups = "drop")
  
  # Step 4: Category name replacements
  replacements <- c(
    "AcetylcholinesteraseActivityModulation" = "Acetylcholinesterase Activity Modulation",
    "AdenosineReceptorModulation" = "Adenosine Receptor Modulation",
    "AdrenergicReceptorModulation" = "Adrenergic Receptor Modulation",
    "DopamineReceptorModulation" = "Dopamine Receptor Modulation",
    "DopamineTransporterActivityModulation" = "Dopamine Transporter Activity Modulation",
    "RetinoicAcidReceptorModulation" = "Retinoic Acid Receptor Modulation",
    "ATMoS,RatAcuteOralToxicity" = "ATMoS,Rat Acute Oral Toxicity",
    "GlutamateIonChannelReceptorModulation" = "Glutamate Ion Channel Receptor Modulation",
    "Cancer-KCC4:EpigeneticAlterations" = "Cancer-KCC4:Epigenetic Alterations",
    "HistamineReceptorModulation" = "Histamine Receptor Modulation",
    "MetabotropicGlutamateReceptorModulation" = "Metabotropic GlutamateReceptor Modulation",
    "RatAcuteDermalToxicity" = "Rat Acute Dermal Toxicity",
    "RatAcuteInhalationToxicity" = "Rat Acute Inhalation Toxicity",
    "RatAcuteOralToxicity" = "Rat Acute Oral Toxicity",
    "NorepinephrineTransporterModulation" = "Norepinephrine Transporter Modulation",
    "MuscarinicAcetylcholineReceptorModulation" = "Muscarinic Acetylcholine Receptor Modulation",
    "Gamma-aminobutyricAcidReceptorModulation" = "Gamma-aminobutyric Acid Receptor Modulation"
  )
  
  for (key in names(replacements)) {
    assay_search$Category <- gsub(key, replacements[[key]], assay_search$Category)
  }
  
  # Step 5: Remove specific unwanted categories
  assay_search <- subset(assay_search, !(Category %in% c("curve_surfer_workflow", "ivive_workflow")))
  
  # Step 6: Select and order columns
  assay_search2 <- assay_search[, c("Event.Label", "Category", "Total.Events")]
  assay_search2 <- assay_search2[order(assay_search2$Category), ]
  
  # Step 7: Adjust Category for specific Event.Labels
  assay_search2$Category[assay_search2$Event.Label %in% c("Retinoic Acid Receptor Activity", 
                                                          "Retinoid X Receptor Activation")] <- "cHTS"
  
  # Return final result
  return(assay_search2)
}


result <- process_assay_search(chemical_search, Tag_tree)

