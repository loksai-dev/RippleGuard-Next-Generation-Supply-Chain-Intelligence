import pyTigerGraph as tg
import json
import os

# ─────────────────────────────────────────
# TIGERGRAPH CONFIG
# ─────────────────────────────────────────
TG_HOST = "http://localhost"
TG_RESTPP = "9000"
TG_GSPORT = "14240"
TG_GRAPH = "MyGraph"
TG_USERNAME = "tigergraph"
TG_PASSWORD = "tigergraph"

def setup_graph():
    print("Connecting to TigerGraph...")
    conn = tg.TigerGraphConnection(
        host=TG_HOST,
        restppPort=TG_RESTPP,
        gsPort=TG_GSPORT,
        username=TG_USERNAME,
        password=TG_PASSWORD,
    )

    print("Dropping existing graph and creating schema...")
    gsql = f"""
    DROP ALL

    CREATE VERTEX Regulation (PRIMARY_ID id STRING, name STRING) WITH primary_id_as_attribute="true"
    CREATE VERTEX Event (PRIMARY_ID id STRING, event_type STRING, severity STRING) WITH primary_id_as_attribute="true"
    CREATE VERTEX Product (PRIMARY_ID id STRING, name STRING, category STRING) WITH primary_id_as_attribute="true"
    CREATE VERTEX Supplier (PRIMARY_ID id STRING, name STRING, tier INT, country STRING) WITH primary_id_as_attribute="true"
    CREATE VERTEX Facility (PRIMARY_ID id STRING, name STRING, facility_type STRING) WITH primary_id_as_attribute="true"

    CREATE DIRECTED EDGE SUPPLIES (FROM Supplier, TO Supplier) WITH REVERSE_EDGE="reverse_supplies"
    CREATE DIRECTED EDGE OWNED_BY (FROM Facility, TO Supplier) WITH REVERSE_EDGE="reverse_owned_by"
    CREATE DIRECTED EDGE PRODUCES (FROM Facility, TO Product) WITH REVERSE_EDGE="reverse_produces"
    CREATE DIRECTED EDGE AFFECTED_BY (FROM Supplier, TO Event) WITH REVERSE_EDGE="reverse_affected_by"
    CREATE DIRECTED EDGE VIOLATES (FROM Supplier, TO Regulation) WITH REVERSE_EDGE="reverse_violates"

    CREATE GRAPH {TG_GRAPH} (Regulation, Event, Product, Supplier, Facility, SUPPLIES, OWNED_BY, PRODUCES, AFFECTED_BY, VIOLATES)
    """

    res = conn.gsql(gsql)
    print(res)

    print("Connecting to created graph...")
    conn = tg.TigerGraphConnection(
        host=TG_HOST,
        restppPort=TG_RESTPP,
        gsPort=TG_GSPORT,
        graphname=TG_GRAPH,
        username=TG_USERNAME,
        password=TG_PASSWORD,
    )

    print("Loading Data...")
    data_path = os.path.join(os.path.dirname(__file__), "../data/synthetic_data.json")
    with open(data_path, "r") as f:
        data = json.load(f)

    # ───── LOAD VERTICES
    for v_type, vertices in data["vertices"].items():
        print(f"Upserting {len(vertices)} {v_type} vertices...")
        v_list = []
        for v in vertices:
            v_id = v["id"]
            attrs = {k: v_val for k, v_val in v.items() if k != "id"}
            if "type" in attrs and v_type == "Event":
                attrs["event_type"] = attrs.pop("type")
            elif "type" in attrs and v_type == "Facility":
                attrs["facility_type"] = attrs.pop("type")
            v_list.append((v_id, attrs))
        
        batch_size = 500
        for i in range(0, len(v_list), batch_size):
            conn.upsertVertices(v_type, v_list[i:i+batch_size])

    # ───── LOAD EDGES
    edge_mappings = {
        "SUPPLIES": ("Supplier", "Supplier"),
        "OWNED_BY": ("Facility", "Supplier"),
        "PRODUCES": ("Facility", "Product"),
        "AFFECTED_BY": ("Supplier", "Event"),
        "VIOLATES": ("Supplier", "Regulation")
    }

    for e_type, edges in data["edges"].items():
        print(f"Upserting {len(edges)} {e_type} edges...")
        source_type, target_type = edge_mappings[e_type]
        e_list = []
        for e in edges:
            e_list.append((e["from"], e["to"], {}))
            
        batch_size = 500
        for i in range(0, len(e_list), batch_size):
            conn.upsertEdges(source_type, e_type, target_type, e_list[i:i+batch_size])

    print("✅ Graph Ready")

if __name__ == "__main__":
    setup_graph()
