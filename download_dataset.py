import kagglehub
import shutil
import os
import glob

print("Downloading dataset...")

path = kagglehub.dataset_download(
    "mlg-ulb/creditcardfraud/versions/1"
)

print("Dataset downloaded to:", path)

csv_files = glob.glob(
    os.path.join(path, "**", "*.csv"),
    recursive=True
)

print("CSV files found:", csv_files)

if not csv_files:
    print("\nFiles inside the downloaded dataset:")
    
    for root, dirs, files in os.walk(path):
        for file in files:
            print(os.path.join(root, file))
    
    raise FileNotFoundError(
        "No CSV file was found inside the downloaded dataset."
    )

source_file = csv_files[0]

os.makedirs("data", exist_ok=True)

destination_file = os.path.join(
    "data",
    "creditcard.csv"
)

shutil.copy2(
    source_file,
    destination_file
)

print("\nDataset copied successfully!")
print("Source:", source_file)
print("Destination:", destination_file)