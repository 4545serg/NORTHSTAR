# NORTHSTAR resource bundle format (schema 1)

A bundle is a ZIP archive ending in .nsr.zip. It contains manifest.json and payload files. Example:

    {
      "schema": 1,
      "name": "Example field library",
      "category": "knowledge",
      "files": [
        {"path": "manuals/engine.txt", "sha256": "<64-character lowercase SHA-256>"}
      ]
    }

Allowed categories: models, maps, knowledge, documents, other. Paths must be relative, remain inside the archive, and refer to actual ZIP members. Every payload is SHA-256 verified before any file is activated. The importer rejects unsupported schemas, path traversal and checksum mismatches. Executable files are never run by import.

For simple individual imports, use the Resource Bay file picker. GGUF models go into the model store, MBTiles into the map store, and supported text/PDF documents into the local library.
