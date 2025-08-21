import numpy as np
import pandas as pd
from typing import Dict, List, Any

class BigMSolver:
    def __init__(self):
        self.tableau = None
        self.steps = []
        self.iteration = 0
        self.big_m = 1000000  # Large M value
        
    def solve(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        """Solve LP problem using Big M Method"""
        try:
            self.steps = []
            self.iteration = 0
            
            # Convert to Big M form
            big_m_form = self._convert_to_big_m_form(problem)
            
            # Setup initial tableau
            self.tableau = self._setup_big_m_tableau(big_m_form)
            
            # Add initial tableau step
            self._add_step(
                "Initial Big M Tableau",
                f"Set up the initial tableau with artificial variables having coefficient M = {self.big_m}",
                self._tableau_to_dataframe(big_m_form)
            )
            
            # Solve using modified simplex method
            while not self._is_optimal():
                self.iteration += 1
                
                # Find entering variable
                entering_col = self._find_entering_variable()
                if entering_col == -1:
                    return self._create_unbounded_result()
                
                # Find leaving variable
                leaving_row = self._find_leaving_variable(entering_col)
                if leaving_row == -1:
                    return self._create_unbounded_result()
                
                # Perform pivot operation
                self._pivot(leaving_row, entering_col)
                
                # Add step
                self._add_step(
                    f"Iteration {self.iteration}",
                    f"Pivot operation at row {leaving_row}, column {entering_col}",
                    self._tableau_to_dataframe(big_m_form)
                )
                
                # Safety check
                if self.iteration > 100:
                    return {
                        'status': 'error',
                        'message': 'Maximum iterations exceeded'
                    }
            
            # Check for artificial variables in solution
            solution = self._extract_big_m_solution(problem, big_m_form)
            
            # Check feasibility
            if self._has_artificial_variables_in_solution(big_m_form):
                return {
                    'status': 'infeasible',
                    'message': 'Artificial variables remain in the optimal solution. Problem is infeasible.',
                    'steps': self.steps
                }
            
            return {
                'status': 'optimal',
                'variables': solution['variables'],
                'objective_value': solution['objective_value'],
                'steps': self.steps
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f"Error in Big M method: {str(e)}"
            }
    
    def _convert_to_big_m_form(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        """Convert problem to Big M form by adding artificial variables"""
        objective = problem['objective'].copy()
        constraints = [row.copy() for row in problem['constraints']]
        constraint_types = problem['constraint_types'].copy()
        rhs = problem['rhs'].copy()
        
        # If minimizing, convert to maximization
        if problem['type'] == 'minimize':
            objective = [-c for c in objective]
        
        # Track variable types
        num_original = len(objective)
        num_slack = 0
        num_surplus = 0
        num_artificial = 0
        
        # Add slack, surplus, and artificial variables
        for i, constraint_type in enumerate(constraint_types):
            if constraint_type == '<=':
                # Add slack variable
                num_slack += 1
                for j, row in enumerate(constraints):
                    if j == i:
                        row.append(1)  # Slack variable coefficient
                    else:
                        row.append(0)
                objective.append(0)  # Slack variables don't affect objective
                
            elif constraint_type == '>=':
                # Add surplus variable (negative) and artificial variable
                num_surplus += 1
                num_artificial += 1
                
                for j, row in enumerate(constraints):
                    if j == i:
                        row.extend([-1, 1])  # Surplus (negative), then artificial
                    else:
                        row.extend([0, 0])
                
                objective.extend([0, -self.big_m])  # Surplus: 0, Artificial: -M
                
            elif constraint_type == '=':
                # Add artificial variable only
                num_artificial += 1
                
                for j, row in enumerate(constraints):
                    if j == i:
                        row.append(1)  # Artificial variable
                    else:
                        row.append(0)
                
                objective.append(-self.big_m)  # Artificial variable: -M
        
        return {
            'objective': objective,
            'constraints': constraints,
            'rhs': rhs,
            'original_type': problem['type'],
            'num_original': num_original,
            'num_slack': num_slack,
            'num_surplus': num_surplus,
            'num_artificial': num_artificial
        }
    
    def _setup_big_m_tableau(self, big_m_form: Dict[str, Any]) -> np.ndarray:
        """Setup the Big M tableau"""
        num_vars = len(big_m_form['objective'])
        num_constraints = len(big_m_form['constraints'])
        
        # Create tableau
        tableau_height = num_constraints + 1  # +1 for objective row
        tableau_width = num_vars + 1  # +1 for RHS
        
        tableau = np.zeros((tableau_height, tableau_width))
        
        # Fill constraint rows
        for i in range(num_constraints):
            for j in range(num_vars):
                tableau[i][j] = big_m_form['constraints'][i][j]
            tableau[i][-1] = big_m_form['rhs'][i]
        
        # Fill objective row
        for j in range(num_vars):
            tableau[-1][j] = -big_m_form['objective'][j]  # Negative for maximization
        
        # Eliminate artificial variables from objective row
        self._eliminate_artificial_variables_from_objective(tableau, big_m_form)
        
        return tableau
    
    def _eliminate_artificial_variables_from_objective(self, tableau: np.ndarray, big_m_form: Dict[str, Any]):
        """Eliminate artificial variables from objective row"""
        num_original = big_m_form['num_original']
        num_slack = big_m_form['num_slack']
        num_surplus = big_m_form['num_surplus']
        
        # Find artificial variable columns
        artificial_start = num_original + num_slack + num_surplus
        
        constraint_idx = 0
        for i, constraint_type in enumerate(['<=' if 'constraint_types' not in big_m_form else None]):
            # This is a simplified version - in practice, we need the original constraint types
            pass
        
        # For each artificial variable column that has a 1 in some constraint row,
        # eliminate it from the objective row
        for col in range(artificial_start, len(big_m_form['objective'])):
            for row in range(len(tableau) - 1):  # Exclude objective row
                if abs(tableau[row][col] - 1) < 1e-10:  # Found basic artificial variable
                    # Subtract M times this row from objective row
                    multiplier = self.big_m
                    for j in range(len(tableau[row])):
                        tableau[-1][j] -= multiplier * tableau[row][j]
                    break
    
    def _is_optimal(self) -> bool:
        """Check if current tableau is optimal"""
        objective_row = self.tableau[-1][:-1]  # Exclude RHS
        return all(val >= -1e-10 for val in objective_row)
    
    def _find_entering_variable(self) -> int:
        """Find entering variable (most negative in objective row)"""
        objective_row = self.tableau[-1][:-1]
        min_val = min(objective_row)
        if min_val >= -1e-10:
            return -1  # Optimal
        return list(objective_row).index(min_val)
    
    def _find_leaving_variable(self, entering_col: int) -> int:
        """Find leaving variable using minimum ratio test"""
        min_ratio = float('inf')
        leaving_row = -1
        
        for i in range(len(self.tableau) - 1):  # Exclude objective row
            if self.tableau[i][entering_col] > 1e-10:  # Only positive entries
                ratio = self.tableau[i][-1] / self.tableau[i][entering_col]
                if ratio >= 0 and ratio < min_ratio:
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
            if i != pivot_row and abs(self.tableau[i][pivot_col]) > 1e-10:
                multiplier = self.tableau[i][pivot_col]
                for j in range(len(self.tableau[i])):
                    self.tableau[i][j] -= multiplier * self.tableau[pivot_row][j]
    
    def _extract_big_m_solution(self, original_problem: Dict[str, Any], big_m_form: Dict[str, Any]) -> Dict[str, Any]:
        """Extract solution from Big M tableau"""
        num_original = big_m_form['num_original']
        variables = {}
        
        # Initialize original variables
        for i in range(num_original):
            variables[f'x{i+1}'] = 0.0
        
        # Find basic variables
        for col in range(num_original):
            column_vals = self.tableau[:-1, col]  # Exclude objective row
            if sum(abs(val) for val in column_vals if abs(val) > 1e-10) == 1:
                for row in range(len(column_vals)):
                    if abs(column_vals[row] - 1) < 1e-10:
                        variables[f'x{col+1}'] = max(0, self.tableau[row][-1])  # Ensure non-negative
                        break
        
        # Get objective value
        objective_value = self.tableau[-1][-1]
        
        # If original was minimization, negate the result
        if big_m_form['original_type'] == 'minimize':
            objective_value = -objective_value
        
        return {
            'variables': variables,
            'objective_value': objective_value
        }
    
    def _has_artificial_variables_in_solution(self, big_m_form: Dict[str, Any]) -> bool:
        """Check if any artificial variables are in the final basic solution"""
        num_original = big_m_form['num_original']
        num_slack = big_m_form['num_slack']
        num_surplus = big_m_form['num_surplus']
        
        artificial_start = num_original + num_slack + num_surplus
        
        # Check if any artificial variable is basic with non-zero value
        for col in range(artificial_start, len(big_m_form['objective'])):
            column_vals = self.tableau[:-1, col]
            if sum(abs(val) for val in column_vals if abs(val) > 1e-10) == 1:
                for row in range(len(column_vals)):
                    if abs(column_vals[row] - 1) < 1e-10:
                        if self.tableau[row][-1] > 1e-6:  # Non-zero value
                            return True
                        break
        
        return False
    
    def _tableau_to_dataframe(self, big_m_form: Dict[str, Any]) -> pd.DataFrame:
        """Convert tableau to DataFrame for display"""
        num_vars = len(big_m_form['objective'])
        
        # Create column names
        columns = []
        
        # Original variables
        for i in range(big_m_form['num_original']):
            columns.append(f'x{i+1}')
        
        # Slack variables
        for i in range(big_m_form['num_slack']):
            columns.append(f's{i+1}')
        
        # Surplus variables
        for i in range(big_m_form['num_surplus']):
            columns.append(f'e{i+1}')
        
        # Artificial variables
        for i in range(big_m_form['num_artificial']):
            columns.append(f'A{i+1}')
        
        columns.append('RHS')
        
        # Create row names
        rows = [f'Row {i+1}' for i in range(self.tableau.shape[0]-1)] + ['Objective']
        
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
