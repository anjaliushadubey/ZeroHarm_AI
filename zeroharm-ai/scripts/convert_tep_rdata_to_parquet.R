args <- commandArgs(trailingOnly = TRUE)
input_dir <- ifelse(length(args) >= 1, args[[1]], "data/raw/tep")
output_dir <- ifelse(length(args) >= 2, args[[2]], "data/processed/tep")
dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)

files <- c(
  TEP_FaultFree_Training = "TEP_FaultFree_Training.RData",
  TEP_FaultFree_Testing = "TEP_FaultFree_Testing.RData",
  TEP_Faulty_Training = "TEP_Faulty_Training.RData",
  TEP_Faulty_Testing = "TEP_Faulty_Testing.RData"
)

has_arrow <- requireNamespace("arrow", quietly = TRUE)

for (base_name in names(files)) {
  path <- file.path(input_dir, files[[base_name]])
  if (!file.exists(path)) {
    message("Missing: ", path)
    next
  }
  env <- new.env()
  load(path, envir = env)
  object_names <- ls(env)
  message("Loaded ", path, " objects: ", paste(object_names, collapse = ", "))
  for (object_name in object_names) {
    value <- get(object_name, envir = env)
    if (!is.data.frame(value)) next
    output_base <- tolower(gsub("TEP_", "tep_", base_name))
    output_base <- gsub("faultfree", "faultfree", output_base)
    if (has_arrow) {
      out <- file.path(output_dir, paste0(output_base, ".parquet"))
      arrow::write_parquet(value, out)
    } else {
      out <- file.path(output_dir, paste0(output_base, ".csv"))
      write.csv(value, out, row.names = FALSE)
    }
    message("Saved ", out, " rows=", nrow(value), " cols=", ncol(value))
    break
  }
}
