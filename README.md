# 🧠 Multilingual Semantic Search Engine for Amazon Products

This project is a scalable, multilingual semantic search engine designed to map free-form user queries to predefined category labels using NLP embeddings. It enables real-time tagging, filtering, and routing of queries across languages like English and Spanish—without requiring any model training.

## 🚀 Overview

We use the transformer-based model [`distiluse-base-multilingual-cased-v1`](https://huggingface.co/sentence-transformers/distiluse-base-multilingual-cased-v1) to encode both user queries and category labels into a shared vector space. By computing cosine similarity between embeddings, we identify the most relevant category tag—even across different languages.

This architecture is ideal for:
- Multilingual query classification
- Real-time semantic tagging
- Scalable search and filtering

## 🗃️ Dataset

The system uses an Amazon products and categories dataset:
- **Categories**: 248 predefined labels
- **Products**: Over 1.4 million entries

Both datasets are batch inserted into a MySQL database for efficient querying and indexing.

## 🛠️ Tech Stack

- **Model**: `distiluse-base-multilingual-cased-v1` (via Sentence Transformers)
- **Database**: MySQL (via `asyncmy`)
- **Language**: Python
- **Embedding Similarity**: Cosine similarity

## 🧬 Semantic Matching

The semantic search works by:
1. Encoding user queries and category labels into embeddings.
2. Computing cosine similarity between query and category vectors.
3. Selecting the category with the highest similarity score.

This approach is:
- **Zero-shot**: No training required
- **Multilingual**: Works across languages
- **Fast**: Real-time performance

## 🗄️ Database Setup

- **Datasets** 
The datasets for the program to load data in sql should be downloaded by running download_dataset.py.
This will download both amazon_categories.csv and amazon_products.csv, and then the user will have
to move both of the datasets to src/dataset folder.

- **Database** The system connects to a MySQL database using the following environment variables:

```env
DATABASE_URL=mysql+asyncmy://root:admin@localhost:3306/amazon_products
DB_USER=root
DB_PASS=admin
DB_HOST=localhost
DB_PORT=3306
DB_NAME=amazon_products
