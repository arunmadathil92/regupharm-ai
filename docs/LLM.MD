curl -fsSL https://ollama.com/install.sh | sh

ollama --version

Next we need a separate embedding model. It turns document sections and questions into vectors for pgvector to search; it doesn’t chat. In the terminal, run:

ollama pull embeddinggemma