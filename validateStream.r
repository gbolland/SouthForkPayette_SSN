library(sf)
library(SSNbler)
library(mapview)

stream_file <- "/Users/gabrielolland/Downloads/SSN/STREAM.gpkg"
path <- "/Users/gabrielolland/Downloads/SSN/ROutputs/lsn.lsn"

# Read the layer (multilinestring)
streams <- st_read(stream_file, layer = "aldershed_corrected")

# Convert multilinestring to linestring
streams_lines <- st_cast(streams, "LINESTRING")

#create sites df
sitesdf <- data.frame(
  siteName = c("BJC","WSC","CNYC","CPC","SFP@AC","SFP@DWR","SFP@BJC","SFP@CHC",
               "SFP@WC","FC","SFP@CNYC","SHC","SFP@SHC","BC","GO","AC","HP"),
  lat = c(44.134299, 44.144472, 44.1725732, 44.17323, 44.070872, 44.081112,
          44.135740, 44.155124, 44.164747, 44.165344, 44.172027, 44.17224,
          44.166913, 44.16374, 44.19125, 44.20647, 44.24826),
  lon = c(-115.323100, -115.305250, -115.2435716, -115.221950, -115.946224,
          -115.657923, -115.323825, -115.289368, -115.273945, -115.270915,
          -115.243745, -115.221068, -115.221896, -115.192230, -115.248700,
          -115.246970, -115.214700)
)

#convert to simple feature
obs_sites <- st_as_sf(sitesdf, coords = c("lon", "lat"), crs = 4326)

# Create LSN
network <- lines_to_lsn(
  streams = streams_lines,
  check_topology = TRUE,
  lsn_path = path,
  snap_tolerance = 1,
  overwrite = TRUE
)

#convert to same crs - i think its already in the same one
obs_sites <- st_transform(obs_sites, crs = st_crs(network))

#add sites to LSN
sites_lsn <- sites_to_lsn(
  sites = obs_sites,
  edges = network,
  snap_tolerance = 30,
  file_name = "SFP_alder",
  lsn_path = path,
  overwrite = TRUE
)

#plot
mapview(network, color = "blue") + mapview(sites_lsn, col.regions = "red")