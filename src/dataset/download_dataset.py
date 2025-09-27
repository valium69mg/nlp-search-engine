import kagglehub

# Download latest version
path = kagglehub.dataset_download("asaniczka/amazon-products-dataset-2023-1-4m-products")

print("Path to dataset files:", path)

# AFTER DOWNLOAD, MOVE THEM TO THE src/dataset directory