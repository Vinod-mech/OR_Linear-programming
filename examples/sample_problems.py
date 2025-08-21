from typing import Dict, Any, List

def get_sample_problems() -> Dict[str, Dict[str, Any]]:
    """Return a collection of sample Linear Programming problems"""
    
    return {
        "Production Planning (Basic)": {
            "description": """
            A company produces two products A and B. Each unit of A requires 2 hours of labor 
            and 1 unit of raw material. Each unit of B requires 1 hour of labor and 2 units of 
            raw material. The company has 100 hours of labor and 80 units of raw material available. 
            Product A gives a profit of $3 per unit and product B gives $2 per unit. 
            Find the optimal production plan.
            """,
            "formulation": """
            Maximize: Z = 3x₁ + 2x₂
            Subject to:
            1. 2x₁ + x₂ ≤ 100  (Labor constraint)
            2. x₁ + 2x₂ ≤ 80   (Material constraint)
            3. x₁, x₂ ≥ 0      (Non-negativity)
            """,
            "solution": """
            Optimal Solution:
            x₁ = 40 units of product A
            x₂ = 20 units of product B
            Maximum Profit = $160
            """,
            "data": {
                "type": "maximize",
                "objective": "3, 2",
                "constraints": [
                    {"coefficients": "2, 1", "type": "≤", "rhs": 100},
                    {"coefficients": "1, 2", "type": "≤", "rhs": 80}
                ]
            }
        },
        
        "Diet Problem": {
            "description": """
            A nutritionist wants to design a minimum-cost diet that meets certain nutritional 
            requirements. Two foods are available: Food X costs $2 per unit and Food Y costs $3 per unit. 
            Each unit of Food X provides 1 unit of protein and 3 units of carbs. Each unit of Food Y 
            provides 2 units of protein and 1 unit of carbs. The diet must provide at least 8 units 
            of protein and at least 12 units of carbs.
            """,
            "formulation": """
            Minimize: Z = 2x₁ + 3x₂
            Subject to:
            1. x₁ + 2x₂ ≥ 8   (Protein requirement)
            2. 3x₁ + x₂ ≥ 12  (Carb requirement)
            3. x₁, x₂ ≥ 0     (Non-negativity)
            """,
            "solution": """
            Optimal Solution:
            x₁ = 3 units of Food X
            x₂ = 2.5 units of Food Y
            Minimum Cost = $13.50
            """,
            "data": {
                "type": "minimize",
                "objective": "2, 3",
                "constraints": [
                    {"coefficients": "1, 2", "type": "≥", "rhs": 8},
                    {"coefficients": "3, 1", "type": "≥", "rhs": 12}
                ]
            }
        },
        
        "Transportation Problem (Simplified)": {
            "description": """
            A company has two warehouses and wants to supply two retail stores. 
            Warehouse 1 can supply at most 50 units, Warehouse 2 can supply at most 40 units. 
            Store 1 demands exactly 35 units, Store 2 demands exactly 25 units. 
            The cost per unit from Warehouse 1 to Stores 1,2 is $4,$6 respectively. 
            The cost per unit from Warehouse 2 to Stores 1,2 is $5,$3 respectively. 
            Minimize total transportation cost.
            """,
            "formulation": """
            Let x₁ = units from W1 to S1, x₂ = units from W1 to S2
            
            Minimize: Z = 4x₁ + 6x₂ + 5x₃ + 3x₄
            Subject to:
            1. x₁ + x₂ ≤ 50      (W1 supply)
            2. x₃ + x₄ ≤ 40      (W2 supply) 
            3. x₁ + x₃ = 35      (S1 demand)
            4. x₂ + x₄ = 25      (S2 demand)
            5. x₁,x₂,x₃,x₄ ≥ 0   (Non-negativity)
            """,
            "solution": """
            Optimal Solution:
            x₁ = 35, x₂ = 0, x₃ = 0, x₄ = 25
            Minimum Cost = $215
            """,
            "data": {
                "type": "minimize",
                "objective": "4, 6, 5, 3",
                "constraints": [
                    {"coefficients": "1, 1, 0, 0", "type": "≤", "rhs": 50},
                    {"coefficients": "0, 0, 1, 1", "type": "≤", "rhs": 40},
                    {"coefficients": "1, 0, 1, 0", "type": "=", "rhs": 35},
                    {"coefficients": "0, 1, 0, 1", "type": "=", "rhs": 25}
                ]
            }
        },
        
        "Investment Portfolio": {
            "description": """
            An investor has $10,000 to invest in two stocks. Stock A has an expected return of 8% 
            and Stock B has an expected return of 12%. However, Stock B is riskier. The investor 
            wants to invest at least $3,000 in Stock A for stability, and at most $6,000 in Stock B 
            to limit risk. Maximize the expected return.
            """,
            "formulation": """
            Maximize: Z = 0.08x₁ + 0.12x₂
            Subject to:
            1. x₁ + x₂ ≤ 10000  (Budget constraint)
            2. x₁ ≥ 3000        (Minimum in Stock A)
            3. x₂ ≤ 6000        (Maximum in Stock B)
            4. x₁, x₂ ≥ 0       (Non-negativity)
            """,
            "solution": """
            Optimal Solution:
            x₁ = $4,000 in Stock A
            x₂ = $6,000 in Stock B
            Maximum Expected Return = $1,040
            """,
            "data": {
                "type": "maximize",
                "objective": "0.08, 0.12",
                "constraints": [
                    {"coefficients": "1, 1", "type": "≤", "rhs": 10000},
                    {"coefficients": "1, 0", "type": "≥", "rhs": 3000},
                    {"coefficients": "0, 1", "type": "≤", "rhs": 6000}
                ]
            }
        },
        
        "Resource Allocation": {
            "description": """
            A factory produces chairs and tables. Each chair requires 4 hours of carpentry and 
            2 hours of finishing. Each table requires 3 hours of carpentry and 6 hours of finishing. 
            The factory has 240 hours of carpentry time and 300 hours of finishing time available. 
            Chairs give $25 profit each and tables give $40 profit each. Find optimal production.
            """,
            "formulation": """
            Maximize: Z = 25x₁ + 40x₂
            Subject to:
            1. 4x₁ + 3x₂ ≤ 240  (Carpentry time)
            2. 2x₁ + 6x₂ ≤ 300  (Finishing time)
            3. x₁, x₂ ≥ 0       (Non-negativity)
            """,
            "solution": """
            Optimal Solution:
            x₁ = 30 chairs
            x₂ = 40 tables
            Maximum Profit = $2,350
            """,
            "data": {
                "type": "maximize",
                "objective": "25, 40",
                "constraints": [
                    {"coefficients": "4, 3", "type": "≤", "rhs": 240},
                    {"coefficients": "2, 6", "type": "≤", "rhs": 300}
                ]
            }
        }
    }

def get_problem_by_name(name: str) -> Dict[str, Any]:
    """Get a specific problem by name"""
    problems = get_sample_problems()
    return problems.get(name, {})

def get_problem_names() -> List[str]:
    """Get list of all problem names"""
    return list(get_sample_problems().keys())

def get_problems_by_type(problem_type: str) -> Dict[str, Dict[str, Any]]:
    """Get problems filtered by type (maximize/minimize)"""
    all_problems = get_sample_problems()
    filtered_problems = {}
    
    for name, problem in all_problems.items():
        if problem['data']['type'] == problem_type:
            filtered_problems[name] = problem
    
    return filtered_problems
