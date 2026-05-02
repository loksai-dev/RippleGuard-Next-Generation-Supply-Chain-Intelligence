import json
import random
import os

def generate_synthetic_data():
    print("Generating synthetic dataset...")
    
    # 1. Regulations
    regulations = [{"id": f"REG-{i}", "name": f"Regulation {name}"} for i, name in enumerate([
        "Deforestation Act", "Water Scarcity Mandate", "Carbon Emission Limit", 
        "Labor Rights Standard", "Conflict Minerals Rule", "Waste Management Directive",
        "Biodiversity Protection", "Fair Trade Compliance", "Energy Efficiency Law",
        "Packaging Waste Regulation"
    ])]

    # 2. Events
    event_types = ["Drought", "Flood", "Storm", "Earthquake", "Geopolitical Tension", "Labor Strike", "Pandemic", "Cyberattack"]
    events = [{"id": f"EVT-{i}", "type": random.choice(event_types), "severity": random.choice(["Low", "Medium", "High", "Critical"])} for i in range(100)]

    # 3. Products
    categories = ["Electronics", "Automotive", "Apparel", "Food & Beverage", "Pharmaceuticals"]
    products = [{"id": f"PROD-{i}", "name": f"Product {i}", "category": random.choice(categories)} for i in range(250)]

    # 4. Suppliers (Multi-tier)
    countries = ["USA", "China", "India", "Germany", "Brazil", "Mexico", "Vietnam", "Japan", "South Korea", "Taiwan"]
    suppliers = []
    for tier in range(1, 5):
        count = 100 if tier == 1 else (200 if tier == 2 else (300 if tier == 3 else 450))
        for i in range(count):
            suppliers.append({
                "id": f"SUP-T{tier}-{i}",
                "name": f"Supplier T{tier}-{i}",
                "tier": tier,
                "country": random.choice(countries)
            })

    # 5. Facilities
    facility_types = ["Factory", "Warehouse", "Distribution Center", "R&D", "Mining Site"]
    facilities = [{"id": f"FAC-{i}", "name": f"Facility {i}", "type": random.choice(facility_types)} for i in range(800)]

    # EDGES
    
    # SUPPLIES (Supplier -> Supplier)
    # Tier 4 -> Tier 3, Tier 3 -> Tier 2, Tier 2 -> Tier 1
    supplies_edges = []
    t1_sups = [s["id"] for s in suppliers if s["tier"] == 1]
    t2_sups = [s["id"] for s in suppliers if s["tier"] == 2]
    t3_sups = [s["id"] for s in suppliers if s["tier"] == 3]
    t4_sups = [s["id"] for s in suppliers if s["tier"] == 4]
    
    for t2 in t2_sups:
        for _ in range(random.randint(1, 3)):
            supplies_edges.append({"from": t2, "to": random.choice(t1_sups)})
    for t3 in t3_sups:
        for _ in range(random.randint(1, 3)):
            supplies_edges.append({"from": t3, "to": random.choice(t2_sups)})
    for t4 in t4_sups:
        for _ in range(random.randint(1, 3)):
            supplies_edges.append({"from": t4, "to": random.choice(t3_sups)})

    # OWNED_BY (Facility -> Supplier)
    owned_by_edges = []
    for fac in facilities:
        owned_by_edges.append({"from": fac["id"], "to": random.choice(suppliers)["id"]})

    # PRODUCES (Facility -> Product)
    produces_edges = []
    for prod in products:
        for _ in range(random.randint(1, 3)):
            produces_edges.append({"from": random.choice(facilities)["id"], "to": prod["id"]})

    # AFFECTED_BY (Supplier -> Event)
    affected_by_edges = []
    for evt in events:
        for _ in range(random.randint(2, 10)):
            affected_by_edges.append({"from": random.choice(suppliers)["id"], "to": evt["id"]})

    # VIOLATES (Supplier -> Regulation)
    violates_edges = []
    violators = random.sample(suppliers, int(len(suppliers) * 0.1))
    for violator in violators:
        violates_edges.append({"from": violator["id"], "to": random.choice(regulations)["id"]})

    data = {
        "vertices": {
            "Regulation": regulations,
            "Event": events,
            "Product": products,
            "Supplier": suppliers,
            "Facility": facilities
        },
        "edges": {
            "SUPPLIES": supplies_edges,
            "OWNED_BY": owned_by_edges,
            "PRODUCES": produces_edges,
            "AFFECTED_BY": affected_by_edges,
            "VIOLATES": violates_edges
        }
    }
    
    os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
    with open(os.path.join(os.path.dirname(__file__), "synthetic_data.json"), "w") as f:
        json.dump(data, f, indent=4)
        
    print(f"Data generated successfully! Vertices: {sum(len(v) for v in data['vertices'].values())}, Edges: {sum(len(e) for e in data['edges'].values())}")

if __name__ == "__main__":
    generate_synthetic_data()
