# TigerGraph Integration for GraphRAG

This repository demonstrates a powerful GraphRAG architecture. While our hackathon prototype utilizes a local `NetworkX` graph for zero-setup deployments, the platform is structurally designed to interface with a production **TigerGraph** instance.

## Why TigerGraph?

TigerGraph is a distributed native graph database capable of real-time deep link analytics across billions of nodes and edges. It provides significant advantages over traditional relational or vector databases when mapping multi-tier supply chains:

1. **Multi-Hop Traversal**: TigerGraph excels at querying multi-hop connections (e.g., Company -> Owns -> Facility -> Produces -> Product -> Supplies -> Client). In vector databases, this often leads to information loss and context noise.
2. **Real-time Telemetry**: It allows the AI engine to query live changing states, like immediate risk propagation when a lower-tier supplier faces a regulatory violation.
3. **GSQL Query Language**: Complex logic can be pushed down directly into the database engine, returning highly compressed, relevant sub-graphs to the LLM.

## Architecture

1. **Data Ingestion**: Raw entity and relationship data (nodes and edges) are piped into the TigerGraph schema.
2. **Vector + Graph Hybrid**: Nodes have text embeddings attached to them to allow hybrid search. We first perform a semantic search to identify the starting node, then use graph traversal to gather context.
3. **Context Injection**: The resulting exact multi-hop context is injected into the LLM prompt.

## TigerGraph Setup

If you have a running TigerGraph instance, you can use `backend/tigergraph_loader.py` to map the local dataset into your cloud graph.

```bash
# Example execution to load data
python backend/tigergraph_loader.py
```

Ensure your connection details are set in the environment configuration before executing.
