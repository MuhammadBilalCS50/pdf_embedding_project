from __future__ import annotations

import argparse

from backend.embedding_service import create_embeddings_csv


def main():
    parser = argparse.ArgumentParser(description="Create OpenAI embeddings from a PDF and save them to CSV.")
    parser.add_argument("pdf_path", help="Path to the PDF file")
    parser.add_argument("--output", "-o", default=None, help="Output CSV path")
    parser.add_argument("--chunk-size", type=int, default=1000, help="Text chunk size")
    parser.add_argument("--chunk-overlap", type=int, default=150, help="Text chunk overlap")
    args = parser.parse_args()

    csv_path = create_embeddings_csv(
        pdf_path=args.pdf_path,
        output_csv=args.output,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
    )
    print(f"CSV saved at: {csv_path}")


if __name__ == "__main__":
    main()
