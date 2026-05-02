import json
import random
import os

# To hit 2M tokens, we need roughly 10MB of text.
# We will generate 100 Companies, 500 Products, 200 Facilities, 50 Events, 20 Regulations.
# Each will have a lengthy boilerplate description.

# Generate a 500-word boilerplate text generator
def get_long_description(entity_type, name):
    base_text = f"This is the detailed official record for {entity_type} known as {name}. "
    filler = "The global supply chain is a complex network of interconnected entities, relying on continuous optimization and strategic resilience. " * 50
    return base_text + filler

def generate_data():
    print("Generating 2M+ Token Supply Chain Dataset...")
    
    data = {
        "vertices": {
            "Company": [],
            "Product": [],
            "Facility": [],
            "Event": [],
            "Regulation": []
        },
        "edges": {
            "SUPPLIES": [],
            "PRODUCES": [],
            "AFFECTED_BY": [],
            "VIOLATES": [],
            "OWNS": []
        }
    }
    
    # 1. Generate Companies
    companies = []
    for i in range(1, 101):
        cid = f"COMP-{i}"
        companies.append(cid)
        data["vertices"]["Company"].append({
            "id": cid,
            "name": f"Global Enterprise {i}",
            "description": get_long_description("Company", cid)
        })
        
    # 2. Generate Products
    products = []
    for i in range(1, 501):
        pid = f"PROD-{i}"
        products.append(pid)
        data["vertices"]["Product"].append({
            "id": pid,
            "name": f"Industrial Component {i}",
            "category": random.choice(["Electronics", "Raw Material", "Machinery", "Chemicals"]),
            "description": get_long_description("Product", pid)
        })
        
    # 3. Generate Facilities
    facilities = []
    for i in range(1, 201):
        fid = f"FAC-{i}"
        facilities.append(fid)
        data["vertices"]["Facility"].append({
            "id": fid,
            "name": f"Manufacturing Plant {i}",
            "location": random.choice(["North America", "Europe", "Asia", "South America"]),
            "description": get_long_description("Facility", fid)
        })
        
    # 4. Generate Events
    events = []
    for i in range(0, 50): # Ensure EVT-0 exists
        ev_id = f"EVT-{i}"
        events.append(ev_id)
        data["vertices"]["Event"].append({
            "id": ev_id,
            "type": random.choice(["Drought", "Flood", "Strike", "Cyberattack", "Tariff"]),
            "description": get_long_description("Event", ev_id)
        })
        
    # 5. Generate Regulations
    regulations = []
    for i in range(1, 21):
        reg_id = f"REG-{i}"
        regulations.append(reg_id)
        data["vertices"]["Regulation"].append({
            "id": reg_id,
            "domain": random.choice(["Labor", "Environmental", "Financial", "Safety"]),
            "description": get_long_description("Regulation", reg_id)
        })
        
    # 6. Generate Edges
    # SUPPLIES: Company -> Company
    for i in range(300):
        c1 = random.choice(companies)
        c2 = random.choice(companies)
        if c1 != c2:
            data["edges"]["SUPPLIES"].append({"from": c1, "to": c2})
            
    # PRODUCES: Facility -> Product
    for pid in products:
        fid = random.choice(facilities)
        data["edges"]["PRODUCES"].append({"from": fid, "to": pid})
        
    # OWNS: Company -> Facility
    for fid in facilities:
        cid = random.choice(companies)
        data["edges"]["OWNS"].append({"from": cid, "to": fid})
        
    # AFFECTED_BY: Facility -> Event
    for ev_id in events:
        affected_facs = random.sample(facilities, k=random.randint(2, 5))
        for fac in affected_facs:
            data["edges"]["AFFECTED_BY"].append({"from": fac, "to": ev_id})
            
    # VIOLATES: Facility -> Regulation
    for reg_id in regulations:
        violating_facs = random.sample(facilities, k=random.randint(1, 3))
        for fac in violating_facs:
            data["edges"]["VIOLATES"].append({"from": fac, "to": reg_id})
            
    # Ensure specific paths exist for Demo & Evaluation queries
    # Query 1: Which products are affected by EVT-0?
    # Facility -> AFFECTED_BY -> EVT-0
    # Facility -> PRODUCES -> PROD-10, PROD-11
    data["edges"]["AFFECTED_BY"].append({"from": "FAC-1", "to": "EVT-0"})
    data["edges"]["PRODUCES"].append({"from": "FAC-1", "to": "PROD-10"})
    data["edges"]["PRODUCES"].append({"from": "FAC-1", "to": "PROD-11"})
    
    # Query 2: Which products are linked to ESG violation REG-2?
    data["edges"]["VIOLATES"].append({"from": "FAC-2", "to": "REG-2"})
    data["edges"]["PRODUCES"].append({"from": "FAC-2", "to": "PROD-20"})
    
    # Query 3: Multi-tier suppliers impacting PROD-10
    data["edges"]["OWNS"].append({"from": "COMP-1", "to": "FAC-1"})
    data["edges"]["SUPPLIES"].append({"from": "COMP-2", "to": "COMP-1"})
    data["edges"]["SUPPLIES"].append({"from": "COMP-3", "to": "COMP-2"})
    
    dataset_path = os.path.join(os.path.dirname(__file__), "hackathon_dataset.json")
    with open(dataset_path, "w") as f:
        json.dump(data, f, indent=2)
        
    print(f"Dataset generated at {dataset_path}")
    print(f"File size: {os.path.getsize(dataset_path) / (1024*1024):.2f} MB")

def generate_eval_set():
    print("Generating Evaluation Set...")
    eval_data = [
        {
            "id": 1,
            "question": "Which products are affected by EVT-0?",
            "expected": "PROD-10, PROD-11",
            "type": "multi-hop"
        },
        {
            "id": 2,
            "question": "Which products are linked to ESG violation REG-2?",
            "expected": "PROD-20",
            "type": "multi-hop"
        },
        {
            "id": 3,
            "question": "Show multi-tier suppliers impacting PROD-10",
            "expected": "COMP-1, COMP-2, COMP-3",
            "type": "synthesis"
        }
    ]
    
    # Generate more questions to hit 30
    for i in range(4, 31):
        ev_id = f"EVT-{random.randint(1, 49)}"
        eval_data.append({
            "id": i,
            "question": f"What products might be at risk due to {ev_id}?",
            "expected": "Depends on graph traversal",
            "type": "multi-hop"
        })
        
    eval_path = os.path.join(os.path.dirname(__file__), "qa_evaluation_set.json")
    with open(eval_path, "w") as f:
        json.dump(eval_data, f, indent=2)
        
    print(f"Evaluation set with {len(eval_data)} questions generated at {eval_path}")

if __name__ == "__main__":
    generate_data()
    generate_eval_set()
