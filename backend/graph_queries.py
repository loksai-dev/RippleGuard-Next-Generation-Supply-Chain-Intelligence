import pyTigerGraph as tg

def install_queries():
    print("Connecting to TigerGraph...")
    conn = tg.TigerGraphConnection(
        host="http://localhost",
        restppPort="9000",
        gsPort="14240",
        graphname="MyGraph",
        username="tigergraph",
        password="tigergraph",
    )
    try:
        conn.apiToken = conn.getToken(conn.createSecret())
    except:
        pass

    queries = """
    USE GRAPH MyGraph
    
    CREATE OR REPLACE QUERY ripple_effect_analysis(STRING event_id) FOR GRAPH MyGraph {
      SumAccum<INT> @depth;
      SetAccum<STRING> @@affected_products;
      
      Start = {Event.*};
      
      Events = SELECT s FROM Start:s WHERE s.id == event_id;
      
      Suppliers = SELECT t FROM Events:s -(reverse_affected_by:e)- Supplier:t
                  ACCUM t.@depth = 1;
                  
      WHILE Suppliers.size() > 0 DO
        Suppliers = SELECT t FROM Suppliers:s -(reverse_supplies:e)- Supplier:t
                    WHERE t.@depth == 0
                    ACCUM t.@depth = s.@depth + 1;
      END;
      
      AllAffectedSuppliers = SELECT s FROM Supplier:s WHERE s.@depth > 0;
      
      Facilities = SELECT t FROM AllAffectedSuppliers:s -(reverse_owned_by:e)- Facility:t;
      
      Products = SELECT t FROM Facilities:s -(PRODUCES:e)- Product:t
                 ACCUM @@affected_products += t.name;
                 
      PRINT @@affected_products;
    }
    
    CREATE OR REPLACE QUERY esg_violation_trace(STRING regulation_id) FOR GRAPH MyGraph {
      SetAccum<STRING> @@violating_products;
      
      Start = {Regulation.*};
      
      Regs = SELECT s FROM Start:s WHERE s.id == regulation_id;
      
      Violators = SELECT t FROM Regs:s -(reverse_violates:e)- Supplier:t;
      
      SumAccum<INT> @depth;
      
      Suppliers = SELECT s FROM Violators:s ACCUM s.@depth = 1;
      
      WHILE Suppliers.size() > 0 DO
        Suppliers = SELECT t FROM Suppliers:s -(reverse_supplies:e)- Supplier:t
                    WHERE t.@depth == 0
                    ACCUM t.@depth = s.@depth + 1;
      END;
      
      AllAffectedSuppliers = SELECT s FROM Supplier:s WHERE s.@depth > 0;
      Facilities = SELECT t FROM AllAffectedSuppliers:s -(reverse_owned_by:e)- Facility:t;
      Products = SELECT t FROM Facilities:s -(PRODUCES:e)- Product:t
                 ACCUM @@violating_products += t.name;
                 
      PRINT @@violating_products;
    }
    
    CREATE OR REPLACE QUERY supply_chain_depth(STRING product_id) FOR GRAPH MyGraph {
      SumAccum<INT> @depth;
      SetAccum<STRING> @@suppliers;
      
      Start = {Product.*};
      
      Prods = SELECT s FROM Start:s WHERE s.id == product_id;
      
      Facilities = SELECT t FROM Prods:s -(reverse_produces:e)- Facility:t;
      
      Suppliers = SELECT t FROM Facilities:s -(OWNED_BY:e)- Supplier:t
                  ACCUM t.@depth = 1, @@suppliers += t.name;
                  
      WHILE Suppliers.size() > 0 DO
        Suppliers = SELECT t FROM Suppliers:s -(SUPPLIES:e)- Supplier:t
                    WHERE t.@depth == 0
                    ACCUM t.@depth = s.@depth + 1, @@suppliers += t.name;
      END;
      
      PRINT @@suppliers;
    }
    
    INSTALL QUERY ripple_effect_analysis, esg_violation_trace, supply_chain_depth
    """
    
    print("Installing GSQL queries (This may take a few minutes)...")
    res = conn.gsql(queries)
    print(res)
    print("Queries installed successfully!")

if __name__ == '__main__':
    install_queries()
