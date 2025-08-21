import numpy as np
import pandas as pd
from typing import Dict, List, Any

class SimplexSolver:
    def __init__(self):
        self.tableau = None
        self.steps = []
        self.iteration = 0
        
    def solve(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        """Solve LP problem using Simplex Method"""
        try:
            self.steps = []
            self.iteration = 0
            
            # Convert to standard form
            standard_form = self._convert_to_standard_form(problem)
            
            # Setup initial tableau
            self.tableau = self._setup_initial_tableau(standard_form)
            
            # Add initial tableau step
            self._add_step(
                "Initial Tableau Setup",
                "Set up the initial simplex tableau with slack variables.",
                self._tableau_to_dataframe()
            )
            
            # Solve using simplex iterations
            while not self._is_optimal():
                self.iteration += 1
                
                # Find entering variable (most negative in objective row)
                entering_col = self._find_entering_variable()
                if entering_col == -1:
                    return self._create_unbounded_result()
                
                # Find leaving variable (minimum ratio test)
                leaving_row = self._find_leaving_variable(entering_col)
                if leaving_row == -1:
                    return self._create_unbounded_result()
                
                # Perform pivot operation
                self._pivot(leaving_row, entering_col)
                
                # Add step
                self._add_step(
                    f"Iteration {self.iteration}",
                    f"Pivot on element ({leaving_row}, {entering_col}). " +
                    f"Entering variable: x{entering_col+1}, Leaving variable: x{leaving_row+1}",
                    self._tableau_to_dataframe()
                )
                
                # Safety check for infinite loops
                if self.iteration > 100:
                    return {
                        'status': 'error',
                        'message': 'Maximum iterations exceeded. Problem may be cycling.'
                    }
            
            # Extract solution
            solution = self._extract_solution(problem)
            
            return {
                'status': 'optimal',
                'variables': solution['variables'],
                'objective_value': solution['objective_value'],
                'steps': self.steps
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f"Error in simplex method: {str(e)}"
            }
    
    def _convert_to_standard_form(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        """Convert problem to standard form (maximize with ≤ constraints)"""
        objective = problem['objective'].copy()
        constraints = problem['constraints'].copy()
        constraint_types = problem['constraint_types'].copy()
        rhs = problem['rhs'].copy()
        
        # If minimizing, negate objective coefficients
        if problem['type'] == 'minimize':
            objective = [-c for c in objective]
        
        # Convert constraints to ≤ form
        for i, constraint_type in enumerate(constraint_types):
            if constraint_type == '>=':
                # Multiply constraint by -1
                constraints[i] = [-c for c in constraints[i]]
                rhs[i] = -rhs[i]
            elif constraint_type == '=':
                # We'll handle equality constraints by adding artificial variables
                pass
        
        return {
            'objective': objective,
            'constraints': constraints,
            'constraint_types': constraint_types,
            'rhs': rhs,
            'original_type': problem['type']
        }
    
    def _setup_initial_tableau(self, standard_form: Dict[str, Any]) -> np.ndarray:
        """Setup the initial simplex tableau"""
        num_vars = len(standard_form['objective'])
        num_constraints = len(standard_form['constraints'])
        
        # Add slack variables
        tableau_width = num_vars + num_constraints + 1  # +1 for RHS
        tableau_height = num_constraints + 1  # +1 for objective row
        
        tableau = np.zeros((tableau_height, tableau_width))
        
        # Fill constraint rows
        for i in range(num_constraints):
            # Original variables
            for j in range(num_vars):
                tableau[i][j] = standard_form['constraints'][i][j]
            
            # Slack variable (identity matrix)
            tableau[i][num_vars + i] = 1
            
            # RHS
            tableau[i][-1] = standard_form['rhs'][i]
        
        # Fill objective row (bottom row)
        for j in range(num_vars):
            tableau[-1][j] = -standard_form['objective'][j]  # Negative for maximization
        
        return tableau
    
    def _is_optimal(self) -> bool:
        """Check if current tableau represents optimal solution"""
        objective_row = self.tableau[-1][:-1]  # Exclude RHS
        return all(val >= 0 for val in objective_row)
    
    def _find_entering_variable(self) -> int:
        """Find entering variable (most negative in objective row)"""
        objective_row = self.tableau[-1][:-1]  # Exclude RHS
        min_val = min(objective_row)
        if min_val >= 0:
            return -1  # Optimal
        return list(objective_row).index(min_val)
    
    def _find_leaving_variable(self, entering_col: int) -> int:
        """Find leaving variable using minimum ratio test"""
        min_ratio = float('inf')
        leaving_row = -1
        
        for i in range(len(self.tableau) - 1):  # Exclude objective row
            if self.tableau[i][entering_col] > 0:  # Only positive entries
                ratio = self.tableau[i][-1] / self.tableau[i][entering_col]
                if ratio < min_ratio and ratio >= 0:
                    min_ratio = ratio
                    leaving_row = i
        
        return leaving_row
    
    def _pivot(self, pivot_row: int, pivot_col: int):
        """Perform pivot operation"""
        pivot_element = self.tableau[pivot_row][pivot_col]
        
        # Normalize pivot row
        self.tableau[pivot_row] /= pivot_element
        
        # Eliminate other entries in pivot column
        for i in range(len(self.tableau)):
            if i != pivot_row and self.tableau[i][pivot_col] != 0:
                multiplier = self.tableau[i][pivot_col]
                for j in range(len(self.tableau[i])):
                    self.tableau[i][j] -= multiplier * self.tableau[pivot_row][j]
    
    def _extract_solution(self, original_problem: Dict[str, Any]) -> Dict[str, Any]:
        """Extract solution from final tableau"""
        num_original_vars = len(original_problem['objective'])
        variables = {}
        
        # Initialize all variables to 0
        for i in range(num_original_vars):
            variables[f'x{i+1}'] = 0.0
        
        # Find basic variables
        for col in range(num_original_vars):
            # Check if this column represents a basic variable
            column_vals = self.tableau[:-1, col]  # Exclude objective row
            if sum(abs(val) for val in column_vals if abs(val) > 1e-10) == 1:
                # Find the row with 1 in this column
                for row in range(len(column_vals)):
                    if abs(column_vals[row] - 1) < 1e-10:
                        variables[f'x{col+1}'] = self.tableau[row][-1]
                        break
        
        # Get objective value
        objective_value = self.tableau[-1][-1]
        
        # If original problem was minimization, negate objective value
        if original_problem['type'] == 'minimize':
            objective_value = -objective_value
        
        return {
            'variables': variables,
            'objective_value': objective_value
        }
    
    def _tableau_to_dataframe(self) -> pd.DataFrame:
        """Convert tableau to pandas DataFrame for display"""
        num_vars = self.tableau.shape[1] - 1
        
        # Create column names
        columns = [f'x{i+1}' for i in range(num_vars)] + ['RHS']
        
        # Create row names
        rows = [f'Constraint {i+1}' for i in range(self.tableau.shape[0]-1)] + ['Objective']
        
        return pd.DataFrame(self.tableau, columns=columns, index=rows)
    
    def _add_step(self, title: str, explanation: str, table: pd.DataFrame):
        """Add a step to the solution process"""
        self.steps.append({
            'title': title,
            'explanation': explanation,
            'table': table
        })
    
    def _create_unbounded_result(self) -> Dict[str, Any]:
        """Create result for unbounded problem"""
        return {
            'status': 'unbounded',
            'message': 'The problem is unbounded.',
            'steps': self.steps
        }
