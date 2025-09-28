#!/bin/bash

# Set the path to the Media folder
media_path="/media/snapshots"
#archive_path="/media/timelapse/archive"

# Path to the image filter script (adjust if needed)
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
image_filter_script="$script_dir/../image_filter.py"

# Iterate through each subdirectory in the Media folder
for subdir in $media_path/*/; do
  echo "Creating timelapse for directory: $subdir"
  # Extract the folder name
  folder_name=$(basename "$subdir")
  
  # Run image filtering before creating timelapse
  if [ -f "$image_filter_script" ]; then
    echo "Filtering images in $subdir..."
    python3 "$image_filter_script" "$subdir"
    
    if [ $? -eq 0 ]; then
      echo "Image filtering completed successfully"
    else
      echo "Warning: Image filtering failed, proceeding with all images"
    fi
  else
    echo "Warning: Image filter script not found at $image_filter_script, proceeding with all images"
  fi
  
  # Create the timelapse video with the folder name as the filename
  ffmpeg -pattern_type glob -i "$subdir/*.jpg" -c:v libx264 -r 40 -pix_fmt yuv420p -crf 28 -preset slow  -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p" -color_range 2 -movflags +faststart "$media_path/$folder_name-timelapse.mp4" &
  ffmpeg -pattern_type glob -i "$subdir/*.jpg" -c:v libx264 -r 6 -pix_fmt yuv420p -framerate 6 "$media_path/$folder_name-timelapse_6.mp4" &

  # Delete the source JPEG files and the directory
  #rm -rf "$subdir"
  
  #Backup Snapshot images
  #mv "$subdir" "$archive_path/"
  #echo "Moved: $subdir to $archive_path/"
  
done